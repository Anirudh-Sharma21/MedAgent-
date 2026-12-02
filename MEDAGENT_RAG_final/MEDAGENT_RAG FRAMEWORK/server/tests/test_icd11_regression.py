from server.models import ClaimVerification, ClaimTechnicalDetails
from server.services.icd11_service import ICD11LookupService


NOTE = (
    "67-year-old male presents with 3 days of fever, productive cough, shortness of breath, "
    "and right-sided chest pain. Temperature 38.7 C. SpO2 91% on room air. "
    "Crackles over the right lower lung field. Chest X-ray demonstrates right lower lobe consolidation. "
    "Sputum culture has been collected and is pending. Clinical impression is community-acquired pneumonia."
)


def verification(claim, evidence, score=0.78, status="supported"):
    return ClaimVerification(
        id="cl-reg-1", claim=claim, retrievedEvidence=evidence, source="ATS/IDSA Consensus Guidelines",
        sourceType="PubMed Central", relevanceScore=score, nliResult="Entailment (Supported)", status=status,
        plainExplanation="Evidence supports the claim.",
        technicalDetails=ClaimTechnicalDetails(cosineSimilarity=score, tokenOverlap="30.0%", model="test", faissIndexScore=score),
    )


def test_clear_pneumonia_gets_supported_code():
    svc = ICD11LookupService()
    evidence = verification(
        "Community-acquired pneumonia with focal consolidation is supported.",
        "Diagnostic confirmation of community-acquired bacterial pneumonia requires acute lower respiratory symptoms combined with new radiographic infiltrate or focal lobar consolidation.",
        0.80,
    )
    result = svc.resolve_code("community-acquired pneumonia", [evidence], raw_note=NOTE)
    assert result.suggestedCode == "CA01"
    assert result.hierarchy.specificCode == "CA01"
    assert result.status == "Verified"


def test_pending_culture_does_not_create_pathogen_code():
    svc = ICD11LookupService()
    evidence = verification(
        "Community-acquired pneumonia; organism not yet confirmed.",
        "When cultures remain pending, pathogen-specific classification cannot be assigned; code to bacterial pneumonia unspecified.",
        0.82,
    )
    result = svc.resolve_code("community-acquired pneumonia; organism not confirmed", [evidence], raw_note=NOTE)
    assert result.suggestedCode == "CA01"
    assert "legionella" not in result.title.lower()


def test_unsupported_diagnosis_requires_review():
    svc = ICD11LookupService()
    note = "Patient has cough and fatigue. No diagnostic workup confirms the proposed condition."
    result = svc.resolve_code("Legionella pneumonia", [], raw_note=note)
    assert result.suggestedCode == "N/A"
    assert result.status in {"Needs Review", "Terminology Not Found"}
