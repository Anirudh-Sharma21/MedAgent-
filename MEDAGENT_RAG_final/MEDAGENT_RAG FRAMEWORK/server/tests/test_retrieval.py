import pytest
import re
from fastapi.testclient import TestClient

from server.main import app
from server.agents.retrieval_agent import MedicalKnowledgeRetrievalAgent
from server.models import RetrievedEvidenceItem

client = TestClient(app)

# 3 distinct clinical claims from different diagnostic domains
CLAIM_1_PNEUMONIA = "Focal alveolar consolidation on chest radiograph and localized crackles confirm community-acquired bacterial pneumonia."
CLAIM_2_DIABETES = "Distal symmetrical sensorimotor polyneuropathy with monofilament sensory loss and elevated HbA1c in diabetes."
CLAIM_3_ASTHMA = "Acute expiratory polyphonic wheezing and reduced peak expiratory flow rate indicate bronchial asthma exacerbation."


def assert_retrieved_evidence_shape(item: RetrievedEvidenceItem):
    """
    Validates that each retrieved evidence item strictly matches
    the ClaimVerification fields in src/types/clinical.ts.
    """
    assert isinstance(item, RetrievedEvidenceItem)
    assert item.id.startswith("ev-")
    assert isinstance(item.claim, str) and len(item.claim) > 0
    assert isinstance(item.retrievedEvidence, str) and len(item.retrievedEvidence) > 0
    assert isinstance(item.source, str) and len(item.source) > 0
    assert item.sourceType in [
        "WHO ICD-11",
        "PubMed Central",
        "Cochrane Library",
        "UpToDate Clinical",
        "MIMIC-IV Benchmarks",
    ]

    # Relevance and similarity metrics
    assert 0.0 <= item.relevanceScore <= 1.0
    assert 0.0 <= item.technicalDetails.cosineSimilarity <= 1.0
    assert isinstance(item.technicalDetails.faissIndexScore, float)
    assert isinstance(item.technicalDetails.model, str) and len(item.technicalDetails.model) > 0

    # Token overlap format verification (e.g., '35.4%')
    assert re.match(r"^\d+(\.\d+)?%$", item.technicalDetails.tokenOverlap), (
        f"Invalid tokenOverlap format: {item.technicalDetails.tokenOverlap}"
    )


@pytest.fixture(scope="module")
def retrieval_agent():
    return MedicalKnowledgeRetrievalAgent()

class TestMedicalKnowledgeRetrievalAgent:
    """
    Test suite verifying FAISS dense vector retrieval across medical knowledge corpus.
    """

    def test_corpus_loaded(self, retrieval_agent):
        """Verifies corpus contains at least 20 curated documents and FAISS index is populated."""
        assert len(retrieval_agent.documents) >= 20, "Corpus must have at least 20 documents"
        assert retrieval_agent.index is not None
        assert retrieval_agent.index.ntotal >= 20

    def test_retrieval_returns_different_relevant_passages_for_3_claims(self, retrieval_agent):
        """
        Key Requirement: Verify that retrieval returns different, relevant passages
        for 3 different sample claims (Pneumonia, Diabetes, Asthma).
        """
        res_pneumonia = retrieval_agent.retrieve(CLAIM_1_PNEUMONIA, top_k=3)
        res_diabetes = retrieval_agent.retrieve(CLAIM_2_DIABETES, top_k=3)
        res_asthma = retrieval_agent.retrieve(CLAIM_3_ASTHMA, top_k=3)

        assert len(res_pneumonia) == 3
        assert len(res_diabetes) == 3
        assert len(res_asthma) == 3

        # Validate structure of all returned items
        for r in res_pneumonia + res_diabetes + res_asthma:
            assert_retrieved_evidence_shape(r)

        top_pneumonia_id = res_pneumonia[0].id
        top_diabetes_id = res_diabetes[0].id
        top_asthma_id = res_asthma[0].id

        # 1. Assert all 3 top-1 results are distinct passages (not the same result every time)
        assert top_pneumonia_id != top_diabetes_id, (
            f"Pneumonia and Diabetes claims should return different passages! Both returned: {top_pneumonia_id}"
        )
        assert top_diabetes_id != top_asthma_id, (
            f"Diabetes and Asthma claims should return different passages! Both returned: {top_diabetes_id}"
        )
        assert top_pneumonia_id != top_asthma_id, (
            f"Pneumonia and Asthma claims should return different passages! Both returned: {top_pneumonia_id}"
        )

        # 2. Assert condition-specific relevance
        # Pneumonia claim must retrieve CA01 or respiratory passage
        assert res_pneumonia[0].icdCode == "CA01" or res_pneumonia[0].category == "Respiratory"
        assert any(term in res_pneumonia[0].retrievedEvidence.lower() for term in ["pneumonia", "consolidation", "crackles"])

        # Diabetes claim must retrieve Endocrine or 5A11 / 8C01 passage
        assert res_diabetes[0].category == "Endocrine" or res_diabetes[0].icdCode in ["5A11", "8C01", "GB61"]
        assert any(term in res_diabetes[0].retrievedEvidence.lower() for term in ["diabetes", "neuropathy", "glucose", "monofilament"])

        # Asthma claim must retrieve CA23 or asthma passage
        assert res_asthma[0].icdCode == "CA23" or "asthma" in res_asthma[0].retrievedEvidence.lower()
        assert any(term in res_asthma[0].retrievedEvidence.lower() for term in ["asthma", "wheezing", "pef", "airflow"])

    def test_cosine_similarity_ordering(self, retrieval_agent):
        """Verifies retrieved results are ranked in descending order of similarity."""
        results = retrieval_agent.retrieve(CLAIM_1_PNEUMONIA, top_k=5)
        scores = [r.technicalDetails.cosineSimilarity for r in results]
        assert scores == sorted(scores, reverse=True), "Results must be sorted descending by cosine similarity"

    def test_api_retrieve_endpoint(self):
        """Integration test testing POST /api/retrieve with diabetes claim."""
        response = client.post("/api/retrieve", json={"claim": CLAIM_2_DIABETES, "topK": 4})
        assert response.status_code == 200
        data = response.json()
        assert data["status"] == "success"
        assert data["claim"] == CLAIM_2_DIABETES
        assert len(data["results"]) == 4

        top_result = RetrievedEvidenceItem.model_validate(data["results"][0])
        assert_retrieved_evidence_shape(top_result)
        assert top_result.category == "Endocrine"

    def test_api_retrieve_empty_claim_validation(self):
        """Validation test ensuring 400 error on empty claim."""
        response = client.post("/api/retrieve", json={"claim": "  ", "topK": 3})
        assert response.status_code == 400
