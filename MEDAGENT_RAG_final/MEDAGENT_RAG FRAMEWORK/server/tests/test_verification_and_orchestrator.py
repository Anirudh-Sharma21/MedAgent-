import pytest
from fastapi.testclient import TestClient

from server.main import app
from server.agents.verification_agent import FactVerificationAgent
from server.orchestrator import SelfCorrectionOrchestrator
from server.models import ClaimVerification, SelfCorrectionData

client = TestClient(app)

@pytest.fixture(scope="module")
def verification_agent():
    return FactVerificationAgent()

@pytest.fixture(scope="module")
def orchestrator():
    return SelfCorrectionOrchestrator()


class TestFactVerificationAndOrchestrator:
    """
    Test suite verifying Cross-Encoder NLI fact-verification and the RGVR self-correction loop.
    """

    def test_nli_entailment_supported_claim(self, verification_agent):
        """
        Tests that an evidence-grounded claim is correctly verified as Entailment.
        """
        claim = "Localized crackles and alveolar lobar consolidation corroborate community-acquired bacterial pneumonia."
        evidence = (
            "Diagnostic confirmation of community-acquired bacterial pneumonia requires acute lower respiratory "
            "symptoms combined with new radiographic infiltrate or focal lobar consolidation. Auscultatory crackles "
            "strongly correlate with alveolar consolidation."
        )

        verification = verification_agent.verify(
            claim=claim,
            retrieved_evidence=evidence,
            source="ATS/IDSA CAP Guidelines",
            source_type="PubMed Central",
            relevance_score=0.95
        )

        assert isinstance(verification, ClaimVerification)
        assert verification.nliResult == "Entailment (Supported)"
        assert verification.status == "supported"
        assert "corroborates" in verification.plainExplanation.lower() or "entails" in verification.plainExplanation.lower()

    def test_nli_contradiction_unsupported_pathogen_claim(self, verification_agent):
        """
        Tests that a claim asserting a definitive pathogen when cultures are pending
        is flagged as Contradiction or Neutral requiring review.
        """
        unsupported_claim = "The patient exhibits definitive Legionella pneumophila serotype 1 infection."
        evidence = (
            "Sputum culture remains pending and urinary antigen testing has not been executed; pathogen-specific "
            "sub-classification cannot be assigned without laboratory microbiological isolation."
        )

        verification = verification_agent.verify(
            claim=unsupported_claim,
            retrieved_evidence=evidence,
            source="Clinical Infectious Diseases",
            source_type="PubMed Central",
            relevance_score=0.88
        )

        assert isinstance(verification, ClaimVerification)
        assert verification.nliResult in ["Contradiction (Refuted)", "Neutral (Requires Review)"]
        assert verification.status == "needs_review"
        assert verification.status != "supported"

    def test_self_correction_loop_corrects_unsupported_claim(self, orchestrator):
        """
        Key Requirement: Provide a note with a deliberately unsupported claim
        (claiming definitive Legionella when sputum culture is pending) and prove
        that the self-correction loop catches it, executes re-retrieval, regenerates the claim,
        and logs the trace in selfCorrection.steps.
        """
        deliberately_unsupported_note = (
            "Patient presents with persistent cough, fever and shortness of breath for several days. "
            "Right lower lobe crackles noted. SpO2 91% on room air, temperature 38.8°C. Productive yellowish sputum. "
            "Sputum culture pending. The patient exhibits definitive Legionella pneumophila infection. "
            "Further evaluation and empirical antibiotic therapy recommended."
        )

        output = orchestrator.process(deliberately_unsupported_note, max_iterations=3)

        assert output["status"] == "success"
        self_corr: SelfCorrectionData = output["selfCorrection"]

        # 1. Assert self-correction loop was entered and executed iterations
        assert self_corr.iterations >= 1, "Self-correction loop must execute at least 1 iteration"
        assert len(self_corr.steps) >= 1, "Must log at least 1 SelfCorrectionStep"

        step_1 = self_corr.steps[0]
        assert step_1.iteration == 1
        assert len(step_1.unsupportedDraftClaim) > 0
        assert len(step_1.detectedIssue) > 0
        assert len(step_1.reRetrievalQuery) > 0
        assert len(step_1.newEvidenceRetrieved) > 0
        assert len(step_1.correctedClaim) > 0
        assert "→" in step_1.confidenceGain

        # 2. Verify the corrected claim downgraded unconfirmed pathogen to unspecified/pending
        assert any(
            term in step_1.correctedClaim.lower()
            for term in ["unspecified", "pending", "culture", "ca01", "bacterial pneumonia"]
        ), f"Corrected claim did not properly revise pathogen assertion: {step_1.correctedClaim}"

        # 3. Verify evidence claims updated status to 'corrected' or 'supported'
        verifications = output["evidenceClaims"]
        has_corrected_or_supported = any(
            v.status in ["corrected", "supported"] for v in verifications
        )
        assert has_corrected_or_supported

    def test_api_analyze_with_self_correction_payload(self):
        """
        Integration test verifying POST /api/analyze returns selfCorrection payload
        matching src/types/clinical.ts.
        """
        note = (
            "Patient presents with cough and fever. Right lower lobe crackles and consolidation. "
            "Legionella pneumophila infection claimed while sputum culture pending."
        )
        response = client.post("/api/analyze", json={"rawNote": note})
        assert response.status_code == 200
        data = response.json()

        assert "selfCorrection" in data
        assert "evidenceClaims" in data
        assert "documentation" in data
        assert "metrics" in data

        self_corr = data["selfCorrection"]
        assert "iterations" in self_corr
        assert "finalConfidence" in self_corr
        assert "steps" in self_corr
        assert isinstance(self_corr["steps"], list)
        assert len(self_corr["steps"]) >= 1

        first_step = self_corr["steps"][0]
        for field in [
            "iteration",
            "unsupportedDraftClaim",
            "detectedIssue",
            "reRetrievalQuery",
            "newEvidenceRetrieved",
            "correctedClaim",
            "confidenceGain",
        ]:
            assert field in first_step, f"Missing {field} in selfCorrection step"
