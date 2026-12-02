import pytest
from fastapi.testclient import TestClient

from server.main import app
from server.agents.transcription_agent import ClinicalTranscriptionAgent
from server.models import ClinicalDocumentationData

client = TestClient(app)

# 3 Existing rawNote inputs from src/data/sampleCases.ts

SAMPLE_NOTE_1_PNEUMONIA = (
    "Patient presents with persistent cough, fever and shortness of breath for several days. "
    "Physical examination indicates respiratory symptoms including right lower lobe crackles, "
    "tachypnea, and bronchial breath sounds. SpO2 91% on room air, temperature 38.8°C. "
    "Productive sputum with purulent yellowish appearance. Sputum culture pending; preliminary "
    "chest radiograph demonstrates focal right lower lobe alveolar consolidation without "
    "pleural effusion. Further evaluation and empirical antibiotic therapy recommended."
)

SAMPLE_NOTE_2_DIABETES = (
    "58-year-old female with long-standing metabolic disorder presenting for routine review "
    "and progressive bilateral lower extremity burning paresthesias and numbness in a stocking distribution. "
    "Fasting plasma glucose 188 mg/dL, HbA1c 9.4%. Monofilament testing confirms decreased sensation "
    "across bilateral plantar surfaces. Urinalysis demonstrates microalbuminuria (spot urine "
    "albumin-to-creatinine ratio 145 mg/g). No focal motor deficit or foot ulceration detected."
)

SAMPLE_NOTE_3_ASTHMA = (
    "29-year-old female known asthmatic presents with acute onset expiratory wheezing, chest tightness, "
    "and dyspnea triggered by seasonal allergen exposure. Speaks in short sentences. Auscultation reveals "
    "diffuse bilateral expiratory polyphonic wheezes and prolonged expiratory phase. Peak Expiratory Flow "
    "(PEF) measured at 52% of personal best. No stridor, no peripheral edema. Afebrile at 36.7°C."
)


def assert_clinical_documentation_shape(doc: ClinicalDocumentationData):
    """
    Sanity-check helper validating all fields required by src/types/clinical.ts
    """
    assert isinstance(doc, ClinicalDocumentationData), "Must be an instance of ClinicalDocumentationData"

    # patientSummary: non-empty string
    assert isinstance(doc.patientSummary, str), "patientSummary must be a string"
    assert len(doc.patientSummary.strip()) > 0, "patientSummary must not be empty"

    # clinicalFindings: list of strings
    assert isinstance(doc.clinicalFindings, list), "clinicalFindings must be a list"
    assert len(doc.clinicalFindings) > 0, "clinicalFindings must have at least one entry"
    for item in doc.clinicalFindings:
        assert isinstance(item, str) and len(item.strip()) > 0

    # symptoms: list of strings
    assert isinstance(doc.symptoms, list), "symptoms must be a list"
    assert len(doc.symptoms) > 0, "symptoms must have at least one entry"
    for item in doc.symptoms:
        assert isinstance(item, str) and len(item.strip()) > 0

    # possibleInterpretation: non-empty string
    assert isinstance(doc.possibleInterpretation, str), "possibleInterpretation must be a string"
    assert len(doc.possibleInterpretation.strip()) > 0, "possibleInterpretation must not be empty"

    # supportingEvidenceSummary: list of strings
    assert isinstance(doc.supportingEvidenceSummary, list), "supportingEvidenceSummary must be a list"
    for item in doc.supportingEvidenceSummary:
        assert isinstance(item, str) and len(item.strip()) > 0

    # vitalSigns: dict of string -> string
    if doc.vitalSigns is not None:
        assert isinstance(doc.vitalSigns, dict), "vitalSigns must be a dict"
        for k, v in doc.vitalSigns.items():
            assert isinstance(k, str) and isinstance(v, str)

    # differentialDiagnosis: list of strings
    assert isinstance(doc.differentialDiagnosis, list), "differentialDiagnosis must be a list"
    assert len(doc.differentialDiagnosis) > 0, "differentialDiagnosis must contain at least one diagnosis"
    for item in doc.differentialDiagnosis:
        assert isinstance(item, str) and len(item.strip()) > 0


class TestClinicalTranscriptionAgentCases:
    """
    Sanity-check test suite testing the 3 clinical cases from SAMPLE_CASES
    """

    def setup_method(self):
        self.agent = ClinicalTranscriptionAgent()

    def test_case_1_pneumonia_shape(self):
        """
        Test Case 1: Bacterial Pneumonia (MR-001)
        """
        doc, provider = self.agent.transcribe(SAMPLE_NOTE_1_PNEUMONIA)
        assert_clinical_documentation_shape(doc)
        assert any(k.lower() in ["spo2", "temp"] for k in (doc.vitalSigns or {}).keys()), (
            "Vital signs should capture SpO2 or Temp"
        )

    def test_case_2_diabetes_shape(self):
        """
        Test Case 2: Type 2 Diabetes with Peripheral Neuropathy (MR-002)
        """
        doc, provider = self.agent.transcribe(SAMPLE_NOTE_2_DIABETES)
        assert_clinical_documentation_shape(doc)
        assert any("5a11" in d.lower() or "diabet" in d.lower() for d in doc.differentialDiagnosis), (
            "Differential diagnosis should reference diabetes"
        )

    def test_case_3_asthma_shape(self):
        """
        Test Case 3: Acute Bronchial Asthma Exacerbation (MR-003)
        """
        doc, provider = self.agent.transcribe(SAMPLE_NOTE_3_ASTHMA)
        assert_clinical_documentation_shape(doc)
        assert any("ca23" in d.lower() or "asthma" in d.lower() for d in doc.differentialDiagnosis), (
            "Differential diagnosis should reference asthma"
        )

    def test_api_endpoint_pneumonia(self):
        """
        Integration test verifying POST /api/analyze endpoint with Case 1
        """
        response = client.post("/api/analyze", json={"rawNote": SAMPLE_NOTE_1_PNEUMONIA})
        assert response.status_code == 200, f"Expected 200, got {response.status_code}: {response.text}"
        data = response.json()
        assert data["status"] == "success"
        assert "documentation" in data

        doc_data = ClinicalDocumentationData.model_validate(data["documentation"])
        assert_clinical_documentation_shape(doc_data)

    def test_api_endpoint_empty_note_validation(self):
        """
        Validation test verifying error handling on empty note
        """
        response = client.post("/api/analyze", json={"rawNote": "   "})
        assert response.status_code == 400
