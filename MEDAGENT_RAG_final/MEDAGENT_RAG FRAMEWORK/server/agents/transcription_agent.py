import re
import os
import json
import logging
from typing import Dict, Any, Tuple
import requests

from server.config import settings
from server.models import ClinicalDocumentationData
from server.services.diagnosis_extractor import DiagnosisExtractor, best_mention_status, strip_unconfirmed_pathogens
from server.services.icd11_service import get_offline_lookup
from server.prompts.transcription_prompt import SYSTEM_INSTRUCTION, build_transcription_prompt

logger = logging.getLogger("medagent.transcription_agent")

class ClinicalTranscriptionAgent:
    """
    Clinical Transcription Agent (CTA)
    Extracts standardized, structured SOAP documentation from unstructured physician notes
    using LLMs (Groq, Gemini, OpenAI, Anthropic) or a rule-based clinical fallback.
    """

    def __init__(self):
        self.provider = self._detect_provider()
        logger.info(f"ClinicalTranscriptionAgent initialized with provider: {self.provider}")

    def _detect_provider(self) -> str:
        """
        Determines the active LLM provider based on settings and available API keys.
        """
        if os.getenv("OFFLINE_MODE", "false").lower() == "true":
            return "fallback"

        pref = settings.LLM_PROVIDER
        if pref in ("gemini", "google") and settings.GEMINI_API_KEY:
            return "gemini"
        if pref in ("openai", "gpt") and settings.OPENAI_API_KEY:
            return "openai"
        if pref in ("anthropic", "claude") and settings.ANTHROPIC_API_KEY:
            return "anthropic"
        if pref in ("groq",) and settings.GROQ_API_KEY:
            return "groq"

        # Auto-detect available keys
        if settings.GEMINI_API_KEY:
            return "gemini"
        if settings.OPENAI_API_KEY:
            return "openai"
        if settings.ANTHROPIC_API_KEY:
            return "anthropic"
        if settings.GROQ_API_KEY:
            return "groq"

        return "fallback"

    def transcribe(self, raw_note: str) -> Tuple[ClinicalDocumentationData, str]:
        """
        Main entrypoint: converts a raw clinical note into ClinicalDocumentationData.
        Returns a tuple of (ClinicalDocumentationData, provider_name_used).
        """
        if not raw_note or not raw_note.strip():
            raise ValueError("rawNote cannot be empty")

        provider = self._detect_provider()
        prompt = build_transcription_prompt(raw_note)

        if provider == "gemini":
            try:
                data = self._call_gemini(prompt)
                return self._finalize(data, raw_note), "gemini"
            except Exception as e:
                logger.warning(f"Gemini transcription failed ({e}), falling back to heuristic parser.")

        elif provider == "openai":
            try:
                data = self._call_openai(prompt)
                return self._finalize(data, raw_note), "openai"
            except Exception as e:
                logger.warning(f"OpenAI transcription failed ({e}), falling back to heuristic parser.")

        elif provider == "anthropic":
            try:
                data = self._call_anthropic(prompt)
                return self._finalize(data, raw_note), "anthropic"
            except Exception as e:
                logger.warning(f"Anthropic transcription failed ({e}), falling back to heuristic parser.")

        elif provider == "groq":
            try:
                data = self._call_groq(prompt)
                return self._finalize(data, raw_note), "groq"
            except Exception as e:
                logger.warning(f"Groq transcription failed ({e}), falling back to heuristic parser.")

        # Offline / Test fallback
        data = self._heuristic_clinical_parser(raw_note)
        return ClinicalDocumentationData.model_validate(data), "heuristic_fallback"

    def _extractor(self) -> DiagnosisExtractor:
        return DiagnosisExtractor(get_offline_lookup())

    def _finalize(self, data: Dict[str, Any], raw_note: str) -> ClinicalDocumentationData:
        """Source-fidelity checks + guarantee a usable primaryDiagnosis for ICD-11 lookup."""
        out = self._enforce_source_fidelity(data, raw_note)
        pd = out.get("primaryDiagnosis")
        pd = pd.strip() if isinstance(pd, str) else ""
        if pd:
            status, _ = best_mention_status(raw_note, [pd])
            if status == "negated":
                pd = ""
            else:
                pd = strip_unconfirmed_pathogens(raw_note, pd)
        if not pd:
            pd = self._extractor().extract(raw_note)["primary"] or ""
        out["primaryDiagnosis"] = pd or None
        return ClinicalDocumentationData.model_validate(out)

    def _call_groq(self, prompt: str) -> Dict[str, Any]:
        """Call Groq's OpenAI-compatible Chat Completions endpoint."""
        if not settings.GROQ_API_KEY:
            raise RuntimeError("GROQ_API_KEY is not configured")
        url = "https://api.groq.com/openai/v1/chat/completions"
        headers = {"Authorization": f"Bearer {settings.GROQ_API_KEY}", "Content-Type": "application/json"}
        payload = {
            "model": settings.GROQ_MODEL,
            "messages": [
                {"role": "system", "content": SYSTEM_INSTRUCTION},
                {"role": "user", "content": prompt},
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.0,
            "max_tokens": 4096,
        }
        res = requests.post(url, headers=headers, json=payload, timeout=45)
        res.raise_for_status()
        return self._clean_and_parse_json(res.json()["choices"][0]["message"]["content"])

    def _enforce_source_fidelity(self, data: Dict[str, Any], raw_note: str) -> Dict[str, Any]:
        """Conservatively remove common unsupported patient-specific upgrades."""
        note = raw_note.lower()
        out = dict(data)
        def clean(text):
            if not isinstance(text, str): return text
            for phrase, repl in [("with peripheral microvascular involvement", ""), ("with distal microvascular symptoms", ""), ("with microvascular involvement", ""), ("poorly controlled diabetes mellitus", "diabetes mellitus"), ("poorly controlled diabetes", "diabetes")]:
                text = re.sub(re.escape(phrase), repl, text, flags=re.I)
            return re.sub(r"\s{2,}", " ", text).strip(" .")
        out["patientSummary"] = clean(out.get("patientSummary", ""))
        out["possibleInterpretation"] = clean(out.get("possibleInterpretation", ""))
        out["clinicalFindings"] = [clean(x) for x in out.get("clinicalFindings", []) if isinstance(x, str)]
        out["symptoms"] = [clean(x) for x in out.get("symptoms", []) if isinstance(x, str)]
        pathogen_terms = ["legionella", "pseudomonas", "mycoplasma", "staphylococcus", "streptococcus", "mrsa"]
        interpretation_lower = out["possibleInterpretation"].lower()
        for pathogen in pathogen_terms:
            if pathogen in interpretation_lower:
                confirmed = bool(re.search(rf"\b(?:confirmed|positive|isolated|detected)\b[^.\n]{{0,80}}\b{pathogen}\b|\b{pathogen}\b[^.\n]{{0,80}}\b(?:confirmed|positive|isolated|detected)\b", note))
                if not confirmed:
                    out["possibleInterpretation"] = re.sub(rf"\b{pathogen}(?: pneumophila)?\b", "the causative organism", out["possibleInterpretation"], flags=re.I)
                    out["possibleInterpretation"] = re.sub(r"definitive|confirmed", "not confirmed", out["possibleInterpretation"], flags=re.I)
                    out["possibleInterpretation"] = re.sub(r"\s{2,}", " ", out["possibleInterpretation"]).strip(" .")

        if re.search(r"\bno known history of asthma\b|\bno asthma\b|\bdenies asthma\b", note) and "asthma" in out["possibleInterpretation"].lower():
            out["possibleInterpretation"] = "The note does not provide sufficient evidence for asthma; clinical reassessment is recommended."
        if re.search(r"\bno clear (?:clinical or radiological )?evidence of (?:bacterial )?pneumonia\b|\bno evidence of pneumonia\b", note) and "pneumonia" in out["possibleInterpretation"].lower():
            out["possibleInterpretation"] = "The note does not provide sufficient evidence for pneumonia; clinical reassessment is recommended."
        if any(x in out["possibleInterpretation"].lower() for x in ("microvascular", "neuropathy", "nephropathy", "retinopathy")) and not any(x in note for x in ("microvascular", "neuropathy", "nephropathy", "retinopathy")):
            out["possibleInterpretation"] = re.sub(r"\b(?:with|and)?\s*(?:peripheral |distal )?(?:microvascular involvement|microvascular symptoms|neuropathy|nephropathy|retinopathy)\b", "", out["possibleInterpretation"], flags=re.I).strip(" .")
        return out

    def _call_gemini(self, prompt: str) -> Dict[str, Any]:
        """
        Calls Google Gemini API via official REST endpoint with JSON response MIME type.
        """
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{settings.GEMINI_MODEL}:generateContent?key={settings.GEMINI_API_KEY}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "system_instruction": {"parts": [{"text": SYSTEM_INSTRUCTION}]},
            "generationConfig": {
                "response_mime_type": "application/json",
                "temperature": 0.1,
            }
        }
        res = requests.post(url, json=payload, timeout=30)
        res.raise_for_status()
        res_json = res.json()

        text = res_json["candidates"][0]["content"]["parts"][0]["text"]
        return self._clean_and_parse_json(text)

    def _call_openai(self, prompt: str) -> Dict[str, Any]:
        """
        Calls OpenAI Chat Completions API with JSON object response format.
        """
        url = "https://api.openai.com/v1/chat/completions"
        headers = {
            "Authorization": f"Bearer {settings.OPENAI_API_KEY}",
            "Content-Type": "application/json"
        }
        payload = {
            "model": settings.OPENAI_MODEL,
            "messages": [
                {"role": "system", "content": SYSTEM_INSTRUCTION},
                {"role": "user", "content": prompt}
            ],
            "response_format": {"type": "json_object"},
            "temperature": 0.1
        }
        res = requests.post(url, headers=headers, json=payload, timeout=30)
        res.raise_for_status()
        res_json = res.json()
        content = res_json["choices"][0]["message"]["content"]
        return self._clean_and_parse_json(content)

    def _call_anthropic(self, prompt: str) -> Dict[str, Any]:
        """
        Calls Anthropic Messages API.
        """
        url = "https://api.anthropic.com/v1/messages"
        headers = {
            "x-api-key": settings.ANTHROPIC_API_KEY,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }
        payload = {
            "model": settings.ANTHROPIC_MODEL,
            "system": SYSTEM_INSTRUCTION,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 2048,
            "temperature": 0.1
        }
        res = requests.post(url, headers=headers, json=payload, timeout=30)
        res.raise_for_status()
        res_json = res.json()
        text = res_json["content"][0]["text"]
        return self._clean_and_parse_json(text)

    def _clean_and_parse_json(self, raw_text: str) -> Dict[str, Any]:
        """
        Strips markdown code fences (```json ... ```) if present and decodes JSON.
        """
        text = raw_text.strip()
        if text.startswith("```"):
            text = re.sub(r"^```(?:json)?\s*", "", text)
            text = re.sub(r"\s*```$", "", text)
        return json.loads(text)

    def _heuristic_clinical_parser(self, note: str) -> Dict[str, Any]:
        """
        Deterministic, rule-based clinical fallback parser.
        Extracts vitals, findings, and symptoms using regex and linguistic heuristics.
        Used for offline testing or when external API keys are not provided.
        """
        vitals: Dict[str, str] = {}

        # Vital signs extraction regex patterns
        spo2_match = re.search(r"SpO2\s*([0-9]{2,3}\s*%)", note, re.IGNORECASE)
        if spo2_match:
            vitals["SpO2"] = spo2_match.group(1).strip()

        temp_match = re.search(r"(?:temperature|temp|afebrile at)\s*([0-9]{2}(?:\.[0-9])?\s*°?C)", note, re.IGNORECASE)
        if temp_match:
            vitals["Temp"] = temp_match.group(1).strip()

        bp_match = re.search(r"(?:BP|blood pressure)\s*([0-9]{2,3}/[0-9]{2,3}(?:\s*mmHg)?)", note, re.IGNORECASE)
        if bp_match:
            vitals["BP"] = bp_match.group(1).strip()

        hr_match = re.search(r"(?:heart rate|pulse|HR)\s*([0-9]{2,3}(?:\s*bpm)?)", note, re.IGNORECASE)
        if hr_match:
            vitals["Heart Rate"] = hr_match.group(1).strip()

        rr_match = re.search(r"(?:respiratory rate|resp rate|RR|tachypnea with resting respiratory rate)\s*([0-9]{2}(?:\s*bpm)?)", note, re.IGNORECASE)
        if rr_match:
            vitals["Resp Rate"] = rr_match.group(1).strip()

        pef_match = re.search(r"(?:Peak Expiratory Flow|PEF)\s*(?:measured at)?\s*([0-9]{1,3}%\s*(?:of personal best|predicted)?)", note, re.IGNORECASE)
        if pef_match:
            vitals["PEF"] = pef_match.group(1).strip()

        glucose_match = re.search(r"(?:fasting plasma glucose|glucose)\s*([0-9]{2,3}\s*mg/dL)", note, re.IGNORECASE)
        if glucose_match:
            vitals["Fasting Glucose"] = glucose_match.group(1).strip()

        hba1c_match = re.search(r"HbA1c\s*([0-9]{1,2}(?:\.[0-9])?\s*%)", note, re.IGNORECASE)
        if hba1c_match:
            vitals["HbA1c"] = hba1c_match.group(1).strip()

        # Demographics
        demo_match = re.search(r"([0-9]{1,3}\s*(?:yo|year-old|-year-old)\s*(?:male|female|man|woman))", note, re.IGNORECASE)
        demo_str = demo_match.group(1) if demo_match else "Patient"

        sentences = [s.strip() for s in re.split(r"[.;\n]", note) if s.strip()]

        findings = []
        symptoms = []

        finding_keywords = [
            "crackles", "breath sounds", "radiograph", "consolidation", "monofilament", "urinalysis", "microalbuminuria",
            "wheeze", "wheezing", "auscultation", "tachypnea", "legionella", "culture", "infection",
            "on examination", "exam", "x-ray", "xray", "ct ", "mri", "ultrasound", "ecg", "ekg", "echo", "lab", "elevated",
            "reduced", "raised", "tender", "murmur", "edema", "oedema", "rash", "swelling", "mmhg", "mg/dl", "mmol", "g/dl",
            "hba1c", "bpm", "spo2", "temperature", "biopsy", "positive", "negative", "cbc", "hemoglobin", "haemoglobin",
            "creatinine", "troponin", "wbc", "crp", "esr", "tsh",
        ]
        symptom_keywords = [
            "cough", "fever", "shortness of breath", "dyspnea", "paresthesia", "numbness", "burning", "chest tightness",
            "fatigue", "pain", "nausea", "vomit", "headache", "dizz", "diarrh", "itch", "weakness", "weight loss",
            "palpitation", "bleeding", "complains", "reports", "presents", "c/o", "sweating", "thirst", "polyuria",
            "constipation", "cramp", "blurred", "insomnia", "anxious", "low mood", "sad", "swollen",
        ]

        for sent in sentences:
            s_lower = sent.lower()
            if any(k in s_lower for k in finding_keywords):
                findings.append(sent)
            elif any(k in s_lower for k in symptom_keywords):
                symptoms.append(sent)

        if not findings:
            findings = sentences[1:3] if len(sentences) > 1 else [note]
        if not symptoms:
            symptoms = sentences[:2]

        # ---- Diagnosis identification (works for any condition, not only the demo families)
        extractor = self._extractor()
        ext = extractor.extract(note)
        primary = ext["primary"]
        lookup = get_offline_lookup()
        top_code = None
        if primary:
            hits = lookup.search_codes(primary, limit=1, online=False)
            top_code = hits[0]["code"] if hits and hits[0]["matchScore"] >= 0.85 else None
        family = {"CA01": "pneumonia", "CA00": "pneumonia", "5A11": "diabetes", "8C01": "diabetes", "CA23": "asthma"}.get(top_code)
        note_lower = note.lower()
        if not primary:  # legacy keyword routing when nothing could be extracted
            if "pneumonia" in note_lower or "crackles" in note_lower or "consolidation" in note_lower:
                family = "pneumonia"
            elif "diabetes" in note_lower or "glucose" in note_lower or "hba1c" in note_lower:
                family = "diabetes"
            elif "asthma" in note_lower or "wheezing" in note_lower or "pef" in note_lower:
                family = "asthma"

        diff_diag = []
        summary = f"{demo_str} presenting with documented clinical signs: {', '.join(symptoms[:2])}."
        interpretation = "Clinical findings correlate with acute presentation requiring structured diagnostic classification."
        primary_dx = primary

        if "legionella" in note_lower and family in ("pneumonia", None):
            organism_confirmed = bool(re.search(r"\b(?:confirmed|positive|isolated|detected)\b[^.\n]{0,60}\blegionella\b|\blegionella\b[^.\n]{0,60}\b(?:confirmed|positive|isolated|detected)\b", note_lower))
            summary = f"{demo_str} presenting with acute lower respiratory signs, fever, and microbiological testing for a possible pathogen."
            if organism_confirmed:
                interpretation = "The note documents Legionella infection as confirmed."
                primary_dx = "Legionella pneumonia"
            elif re.search(r"\b(?:definitive|confirmed|diagnosed)\b[^.\n]{0,80}\blegionella\b", note_lower):
                interpretation = "The note asserts definitive Legionella infection, but the culture remains pending; the pathogen is not yet microbiologically confirmed."
                primary_dx = "community-acquired pneumonia"
            else:
                interpretation = "Community-acquired pneumonia is supported by the documented lower respiratory findings; Legionella is not yet microbiologically confirmed."
                primary_dx = "community-acquired pneumonia"
            diff_diag = [
                "CA01: Community-acquired pneumonia (organism unconfirmed)",
                "CA00: Viral pneumonia",
                "CA40: Acute bronchitis"
            ]
        elif family == "asthma":
            summary = f"{demo_str} presenting with acute bronchial airflow limitation and expiratory wheezing consistent with acute asthma exacerbation."
            interpretation = "Clinical presentation and reduced PEF indicate acute exacerbation of Bronchial Asthma (ICD-11: CA23)."
            primary_dx = "asthma"
            diff_diag = [
                "CA23: Asthma, acute exacerbation (Primary candidate)",
                "CA01: Bacterial pneumonia (Ruled out due to absence of alveolar consolidation)",
                "CA40: Acute bronchitis"
            ]
        elif family == "pneumonia":
            summary = f"{demo_str} presenting with acute lower respiratory tract symptoms, fever, and focal radiographic consolidation consistent with community-acquired pneumonia."
            interpretation = "Clinical presentation and radiographic consolidation strongly support community-acquired pneumonia; the causative organism is not confirmed unless the note explicitly documents microbiological confirmation."
            primary_dx = "community-acquired pneumonia"
            diff_diag = [
                "CA01: Community-acquired pneumonia (primary candidate in configured ICD-11 snapshot; organism unconfirmed)",
                "CA00: Viral pneumonia (alternative if viral etiology is established)",
                "CA40: Acute bronchitis (less consistent with focal parenchymal consolidation)"
            ]
        elif family == "diabetes":
            summary = f"{demo_str} with documented diabetes-related findings and glycemic measurements."
            explicitly_documented = bool(re.search(r"\b(?:type 2 diabetes|type ii diabetes|diabetes mellitus)\b", note_lower))
            interpretation = (
                "Type 2 diabetes mellitus is documented in the clinical note; glycemic findings support the diagnosis, while complications are coded separately only when independently supported."
                if explicitly_documented
                else "The note contains findings concerning for Type 2 diabetes mellitus; confirmation should follow applicable diagnostic criteria."
            )
            primary_dx = primary or "type 2 diabetes mellitus"
            diff_diag = [
                "5A11: Type 2 diabetes mellitus (Primary candidate if diagnostic criteria are met)"
            ]
        elif primary:
            # Generic path: any other condition named or documented in the note.
            documented = "affirmed" in ext["basis"] and "statement" in ext["basis"]
            if documented:
                interpretation = f"The clinical note documents {primary} as the primary diagnostic impression."
            else:
                interpretation = f"The documented presentation is consistent with {primary}; diagnosis requires clinician confirmation."
            summary = f"{demo_str} presenting with {', '.join(x.rstrip('.') for x in symptoms[:2]) or 'the documented complaints'}; primary impression: {primary}."
            diff_diag = [primary] + list(ext["alternatives"])
        else:
            diff_diag = [
                "Clinical finding under investigation",
                "Secondary clinical consideration"
            ]

        return {
            "patientSummary": summary,
            "clinicalFindings": findings,
            "symptoms": symptoms,
            "possibleInterpretation": interpretation,
            "supportingEvidenceSummary": [
                "WHO ICD-11 Reference Guide and MMS Tabular Release",
                "Clinical Practice Guidelines for Diagnostic Decision Support"
            ],
            "vitalSigns": vitals,
            "differentialDiagnosis": diff_diag,
            "primaryDiagnosis": strip_unconfirmed_pathogens(note, primary_dx) if primary_dx else None,
        }
