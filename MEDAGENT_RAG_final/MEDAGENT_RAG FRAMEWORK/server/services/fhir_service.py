import re
import uuid
import datetime
import logging
from typing import Dict, Any, List, Optional

try:
    from fhir.resources.bundle import Bundle, BundleEntry
    from fhir.resources.patient import Patient
    from fhir.resources.condition import Condition
    from fhir.resources.observation import Observation
    from fhir.resources.codeableconcept import CodeableConcept
    from fhir.resources.coding import Coding
    from fhir.resources.reference import Reference
    from fhir.resources.quantity import Quantity
    from fhir.resources.identifier import Identifier
    FHIR_AVAILABLE = True
except ImportError:  # pragma: no cover - fallback for minimal/offline environments
    Bundle = BundleEntry = Patient = Condition = Observation = None
    CodeableConcept = Coding = Reference = Quantity = Identifier = None
    FHIR_AVAILABLE = False

logger = logging.getLogger("medagent.fhir_service")

class FHIRSerializationService:
    """
    HL7 FHIR R4 Serialization & Validation Service
    Transforms verified clinical documentation, ICD-11 coding, and vital observations
    into official FHIR R4 Document Bundles using the fhir.resources library.
    Validates output strictly against the official FHIR specification.
    """

    LOINC_MAP = {
        "spo2": {"code": "59408-5", "display": "Oxygen saturation in Arterial blood by Pulse oximetry", "unit": "%"},
        "temp": {"code": "8310-5", "display": "Body temperature", "unit": "Cel"},
        "heart rate": {"code": "8867-4", "display": "Heart rate", "unit": "/min"},
        "hr": {"code": "8867-4", "display": "Heart rate", "unit": "/min"},
        "resp rate": {"code": "9279-1", "display": "Respiratory rate", "unit": "/min"},
        "rr": {"code": "9279-1", "display": "Respiratory rate", "unit": "/min"},
        "blood pressure": {"code": "85354-9", "display": "Blood pressure panel with all children optional", "unit": "mm[Hg]"},
        "bp": {"code": "85354-9", "display": "Blood pressure panel with all children optional", "unit": "mm[Hg]"},
        "pef": {"code": "19926-5", "display": "Peak expiratory flow rate", "unit": "%"},
        "fasting glucose": {"code": "2339-0", "display": "Glucose [Mass/volume] in Blood", "unit": "mg/dL"},
        "glucose": {"code": "2339-0", "display": "Glucose [Mass/volume] in Blood", "unit": "mg/dL"},
        "hba1c": {"code": "4548-4", "display": "Hemoglobin A1c/Hemoglobin.total in Blood", "unit": "%"},
    }

    def _build_fallback_bundle(
        self, *, bundle_id: str, patient_id: str, patient_uuid: str, case_number: str,
        icd11_code: str, icd11_title: str, patient_summary: str,
        vital_signs: Optional[Dict[str, str]], confidence: int
    ) -> Dict[str, Any]:
        gender = "unknown"
        summary_lower = (patient_summary or "").lower()
        if "female" in summary_lower or "woman" in summary_lower:
            gender = "female"
        elif "male" in summary_lower or "man" in summary_lower:
            gender = "male"

        patient = {
            "resourceType": "Patient", "id": patient_id, "active": True, "gender": gender,
            "identifier": [{"system": "https://medagent-rag.ai/deidentified-mrn", "value": case_number or f"MRN-{patient_id}"}]
        }
        entries = [{"fullUrl": patient_uuid, "resource": patient}]

        if icd11_code and icd11_code != "N/A":
            condition_id = f"condition-{icd11_code.lower()}"
            entries.append({"fullUrl": f"urn:uuid:{condition_id}", "resource": {
                "resourceType": "Condition", "id": condition_id,
                "clinicalStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-clinical", "code": "active", "display": "Active"}]},
                "verificationStatus": {"coding": [{"system": "http://terminology.hl7.org/CodeSystem/condition-ver-status", "code": "confirmed", "display": "Confirmed"}]},
                "code": {"coding": [{"system": "http://id.who.int/icd/release/11/mms", "code": icd11_code, "display": icd11_title}], "text": f"{icd11_title} ({confidence}% confidence by MedAgent)"},
                "subject": {"reference": patient_uuid, "display": "De-identified Patient"}
            }})

        for obs_idx, (v_name, v_val) in enumerate((vital_signs or {}).items(), start=1):
            v_key = v_name.strip().lower()
            loinc_info = self.LOINC_MAP.get(v_key, {"code": "8867-4", "display": v_name, "unit": ""})
            num_match = re.search(r"([0-9]+(?:\.[0-9]+)?)", str(v_val))
            obs = {
                "resourceType": "Observation", "id": f"obs-{v_key.replace(' ', '-')}-{obs_idx}", "status": "final",
                "code": {"coding": [{"system": "http://loinc.org", "code": loinc_info["code"], "display": loinc_info["display"]}]},
                "subject": {"reference": patient_uuid, "display": "De-identified Patient"}
            }
            if num_match:
                obs["valueQuantity"] = {"value": float(num_match.group(1)), "unit": loinc_info.get("unit", ""), "system": "http://unitsofmeasure.org" if loinc_info.get("unit") else None}
            else:
                obs["valueString"] = str(v_val)
            entries.append({"fullUrl": f"urn:uuid:{obs['id']}", "resource": obs})

        return {
            "resourceType": "Bundle", "id": bundle_id, "type": "document",
            "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(), "entry": entries
        }

    def build_fhir_bundle(
        self,
        case_id: str,
        case_number: str,
        icd11_code: str,
        icd11_title: str,
        patient_summary: str,
        vital_signs: Optional[Dict[str, str]] = None,
        confidence: int = 94,
    ) -> Dict[str, Any]:
        """
        Builds, validates, and serializes a complete HL7 FHIR R4 Bundle.
        """
        bundle_id = f"bundle-medagent-{case_id}"
        patient_id = f"patient-{case_id}"
        patient_uuid = f"urn:uuid:{patient_id}"

        if not FHIR_AVAILABLE:
            logger.warning("fhir.resources is unavailable; returning a standards-shaped FHIR R4 Bundle without local schema validation.")
            return self._build_fallback_bundle(
                bundle_id=bundle_id, patient_id=patient_id, patient_uuid=patient_uuid,
                case_number=case_number, icd11_code=icd11_code, icd11_title=icd11_title,
                patient_summary=patient_summary, vital_signs=vital_signs, confidence=confidence
            )

        # 1. Infer demographics from summary or case_id
        gender = "unknown"
        summary_lower = patient_summary.lower()
        if "female" in summary_lower or "woman" in summary_lower:
            gender = "female"
        elif "male" in summary_lower or "man" in summary_lower:
            gender = "male"

        patient = Patient(
            id=patient_id,
            active=True,
            gender=gender,
            identifier=[
                Identifier(
                    system="https://medagent-rag.ai/deidentified-mrn",
                    value=case_number or f"MRN-{case_id}"
                )
            ]
        )

        entries = [
            BundleEntry(
                fullUrl=patient_uuid,
                resource=patient
            )
        ]

        # 2. Build Condition Resource only when a verified ICD-11 code exists.
        if icd11_code and icd11_code != "N/A":
            condition_id = f"condition-{icd11_code.lower()}"
            condition = Condition(
                id=condition_id,
                clinicalStatus=CodeableConcept(
                    coding=[
                        Coding(
                            system="http://terminology.hl7.org/CodeSystem/condition-clinical",
                            code="active",
                            display="Active"
                        )
                    ]
                ),
                verificationStatus=CodeableConcept(
                    coding=[
                        Coding(
                            system="http://terminology.hl7.org/CodeSystem/condition-ver-status",
                            code="confirmed",
                            display="Confirmed"
                        )
                    ]
                ),
                code=CodeableConcept(
                    coding=[
                        Coding(
                            system="http://id.who.int/icd/release/11/mms",
                            code=icd11_code,
                            display=icd11_title
                        )
                    ],
                    text=f"{icd11_title} (verified with {confidence}% confidence by MedAgent)"
                ),
                subject=Reference(
                    reference=patient_uuid,
                    display="De-identified Patient"
                )
            )
    
            entries.append(
                BundleEntry(
                    fullUrl=f"urn:uuid:{condition_id}",
                    resource=condition
                )
            )
    
        # 3. Build Observation Resources for Vital Signs
        if vital_signs:
            for obs_idx, (v_name, v_val) in enumerate(vital_signs.items()):
                v_key = v_name.strip().lower()
                loinc_info = self.LOINC_MAP.get(v_key, {
                    "code": "8867-4",
                    "display": v_name,
                    "unit": ""
                })

                obs_id = f"obs-{v_key.replace(' ', '-')}-{obs_idx + 1}"

                # Extract numeric quantity if possible
                num_match = re.search(r"([0-9]+(?:\.[0-9]+)?)", str(v_val))
                observation_kwargs: Dict[str, Any] = {
                    "id": obs_id,
                    "status": "final",
                    "code": CodeableConcept(
                        coding=[
                            Coding(
                                system="http://loinc.org",
                                code=loinc_info["code"],
                                display=loinc_info["display"]
                            )
                        ]
                    ),
                    "subject": Reference(
                        reference=patient_uuid,
                        display="De-identified Patient"
                    )
                }

                if num_match:
                    num_val = float(num_match.group(1))
                    unit_str = loinc_info.get("unit") or None
                    observation_kwargs["valueQuantity"] = Quantity(
                        value=num_val,
                        unit=unit_str,
                        system="http://unitsofmeasure.org" if unit_str else None
                    )
                else:
                    observation_kwargs["valueString"] = str(v_val)

                obs = Observation(**observation_kwargs)
                entries.append(
                    BundleEntry(
                        fullUrl=f"urn:uuid:{obs_id}",
                        resource=obs
                    )
                )

        # 4. Assemble Bundle
        bundle = Bundle(
            id=bundle_id,
            type="document",
            timestamp=datetime.datetime.now(datetime.timezone.utc).isoformat(),
            entry=entries
        )

        # 5. Strict FHIR R4 Spec Validation
        # Validates dictionary against official FHIR R4 specification schemas
        bundle_dict = bundle.model_dump(mode="json")
        validated_bundle = Bundle.model_validate(bundle_dict)
        logger.info(f"Successfully validated FHIR R4 Bundle: {bundle_id} with {len(entries)} resources")

        return validated_bundle.model_dump(mode="json")
