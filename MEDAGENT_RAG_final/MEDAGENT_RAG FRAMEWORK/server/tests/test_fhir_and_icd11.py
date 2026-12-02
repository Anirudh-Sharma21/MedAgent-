import pytest
fhir_bundle = pytest.importorskip("fhir.resources.bundle")
from fhir.resources.bundle import Bundle
from fhir.resources.patient import Patient
from fhir.resources.condition import Condition
from fhir.resources.observation import Observation

from server.services.icd11_service import ICD11LookupService
from server.services.fhir_service import FHIRSerializationService
from server.services.knowledge_graph_service import KnowledgeGraphService


def test_icd11_resolution_pneumonia():
    service = ICD11LookupService()
    result = service.resolve_code_from_terminology("Bacterial pneumonia with consolidation")
    candidate = result["candidates"][0]
    assert candidate["code"] == "CA01"
    hierarchy = service.get_hierarchy("CA01")
    assert hierarchy.chapter.startswith("12")
    assert "respiratory" in hierarchy.chapter.lower()
    assert "Pneumonia" in hierarchy.category
    assert len(service.get_alternatives("CA01")) >= 1


def test_icd11_resolution_diabetes():
    service = ICD11LookupService()
    result = service.resolve_code_from_terminology("Type 2 diabetes mellitus with peripheral neuropathy")
    assert result["candidates"][0]["code"] == "5A11"
    hierarchy = service.get_hierarchy("5A11")
    assert "diabetes" in hierarchy.codeTitle.lower()
    assert "Endocrine" in hierarchy.chapter
    assert len(service.get_alternatives("5A11")) >= 1


def test_icd11_resolution_asthma():
    service = ICD11LookupService()
    result = service.resolve_code_from_terminology("Acute severe asthma exacerbation with expiratory wheezing")
    assert result["candidates"][0]["code"] == "CA23"
    assert "Asthma" in service.get_code("CA23")["title"]
    assert len(service.get_alternatives("CA23")) >= 1


def test_fhir_bundle_spec_validation():
    fhir_svc = FHIRSerializationService()
    bundle_dict = fhir_svc.build_fhir_bundle(
        case_id="case-test-1",
        case_number="MR-TEST",
        icd11_code="CA01",
        icd11_title="Bacterial pneumonia",
        patient_summary="62yo male with fever, cough, crackles.",
        vital_signs={"Blood Pressure": "135/85 mmHg", "Heart Rate": "98 bpm", "SpO2": "91% on room air"},
        confidence=95
    )

    # Validate against HL7 FHIR R4 specification using fhir.resources
    bundle = Bundle.model_validate(bundle_dict)
    assert bundle.get_resource_type() == "Bundle"
    assert bundle.type == "document"
    assert len(bundle.entry) >= 4  # Patient, Condition, Observations

    # Find Patient, Condition, and Observation entries
    resource_types = [entry.resource.get_resource_type() for entry in bundle.entry]
    assert "Patient" in resource_types
    assert "Condition" in resource_types
    assert "Observation" in resource_types

    # Check Condition coding conforms to WHO ICD-11
    condition_entry = next(entry for entry in bundle.entry if entry.resource.get_resource_type() == "Condition")
    condition = Condition.model_validate(condition_entry.resource.model_dump())
    coding = condition.code.coding[0]
    assert coding.system == "http://id.who.int/icd/release/11/mms"
    assert coding.code == "CA01"


def test_knowledge_graph_generation():
    kg_svc = KnowledgeGraphService()
    graph = kg_svc.build_graph(
        disease_title="Bacterial pneumonia",
        icd_code="CA01",
        symptoms=["cough", "fever", "dyspnea"],
        findings=["dense focal consolidation", "crackles"],
        differential_diagnoses=["Viral pneumonia", "Asthma"]
    )

    assert "nodes" in graph
    assert "links" in graph
    assert len(graph["nodes"]) >= 5
    assert len(graph["links"]) >= 4

    # Ensure nodes have coordinates and labels
    for node in graph["nodes"]:
        assert "id" in node
        assert "label" in node
        assert "type" in node
        assert "x" in node and "y" in node


def test_icd11_evidence_gated_pneumonia():
    from server.models import ClaimVerification, ClaimTechnicalDetails
    service = ICD11LookupService()
    verification = ClaimVerification(
        id="cl-1",
        claim="Community-acquired pneumonia with focal consolidation is supported.",
        retrievedEvidence="Diagnostic confirmation of community-acquired bacterial pneumonia requires acute lower respiratory symptoms combined with new radiographic infiltrate or focal lobar consolidation.",
        source="ATS/IDSA Consensus Guidelines",
        sourceType="PubMed Central",
        relevanceScore=0.78,
        nliResult="Entailment (Supported)",
        status="supported",
        plainExplanation="Evidence supports the pneumonia diagnosis.",
        technicalDetails=ClaimTechnicalDetails(cosineSimilarity=0.78, tokenOverlap="35.0%", model="test", faissIndexScore=0.78),
    )
    note = "67-year-old male with fever, productive cough, crackles and right lower lobe consolidation. Clinical impression is community-acquired pneumonia. Sputum culture pending."
    result = service.resolve_code("community-acquired pneumonia", [verification], raw_note=note)
    assert result.suggestedCode == "CA01"
    assert result.status in {"Verified", "Provisional"}
    assert result.hierarchy.specificCode == "CA01"
