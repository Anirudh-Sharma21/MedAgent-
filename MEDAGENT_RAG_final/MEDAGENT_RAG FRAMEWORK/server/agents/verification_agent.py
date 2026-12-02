import re
import logging
from typing import List, Tuple, Dict, Any, Optional
import numpy as np

from server.config import settings
from server.models import ClaimVerification, ClaimTechnicalDetails

logger = logging.getLogger("medagent.verification_agent")

class FactVerificationAgent:
    """
    Fact-Verification Agent (FVA)
    Evaluates (Evidence Premise, Clinical Claim Hypothesis) pairs using a pretrained
    NLI Cross-Encoder model (e.g. cross-encoder/nli-deberta-v3-base).
    Classifies entailment, neutral, and contradiction, populating ClaimVerification
    conforming to src/types/clinical.ts.
    """

    def __init__(self, model_name: Optional[str] = None):
        self.model_name = model_name or settings.NLI_MODEL
        self.model = None
        self._label_mapping = {}
        self._fallback_mode = False

        self._init_model()

    def _init_model(self):
        """Initializes the CrossEncoder NLI model or falls back to medical NLI rules."""
        import os
        if os.getenv("USE_NLI_HEURISTIC", "false").lower() == "true":
            logger.info("Using deterministic medical NLI rule engine (USE_NLI_HEURISTIC=true)")
            self._fallback_mode = True
            return

        try:
            from sentence_transformers import CrossEncoder
            try:
                self.model = CrossEncoder(self.model_name, local_files_only=True)
                logger.info(f"Loaded cached NLI Cross-Encoder model: {self.model_name}")
            except Exception:
                if os.getenv("OFFLINE_MODE", "false").lower() == "true":
                    logger.info(f"Offline mode: using medical NLI rule engine for {self.model_name}")
                    self._fallback_mode = True
                    return

                logger.info(f"Downloading/initializing NLI Cross-Encoder model: {self.model_name} ...")
                self.model = CrossEncoder(self.model_name)

            # Inspect id2label from underlying model config
            config_id2label = getattr(self.model.model.config, "id2label", None)
            if config_id2label:
                self._label_mapping = {
                    int(k): str(v).lower() for k, v in config_id2label.items()
                }
            else:
                self._label_mapping = {0: "contradiction", 1: "entailment", 2: "neutral"}

            logger.info(f"NLI Cross-Encoder ready with labels: {self._label_mapping}")

        except Exception as e:
            logger.warning(
                f"Could not load CrossEncoder model ({e}). Using deterministic medical NLI rule engine."
            )
            self._fallback_mode = True

    def verify(
        self,
        claim: str,
        retrieved_evidence: str,
        source: str = "WHO ICD-11",
        source_type: str = "WHO ICD-11",
        relevance_score: float = 0.85,
        claim_id: str = "cl-1",
        technical_details: Optional[ClaimTechnicalDetails] = None,
    ) -> ClaimVerification:
        """
        Verifies a single (Evidence, Claim) pair and returns a ClaimVerification object.
        """
        results = self.verify_batch(
            [(claim, retrieved_evidence, source, source_type, relevance_score, claim_id, technical_details)]
        )
        return results[0]

    def verify_batch(
        self,
        claim_tuples: List[Tuple[str, str, str, str, float, str, Optional[ClaimTechnicalDetails]]]
    ) -> List[ClaimVerification]:
        """
        Batch verification of pairs: (claim, evidence, source, source_type, relevance_score, id, technical_details).
        """
        if not claim_tuples:
            return []

        pairs = [(ev, cl) for (cl, ev, _, _, _, _, _) in claim_tuples]

        if not self._fallback_mode and self.model is not None:
            try:
                raw_scores = self.model.predict(pairs)
                # If raw_scores is 1D for a single pair, convert to 2D
                if len(claim_tuples) == 1 and raw_scores.ndim == 1:
                    raw_scores = np.expand_dims(raw_scores, axis=0)

                # Softmax across logits
                exp_scores = np.exp(raw_scores - np.max(raw_scores, axis=-1, keepdims=True))
                probs = exp_scores / np.sum(exp_scores, axis=-1, keepdims=True)
            except Exception as e:
                logger.warning(f"Error during NLI model inference ({e}), using fallback rules.")
                probs = [self._heuristic_nli(cl, ev) for (cl, ev, _, _, _, _, _) in claim_tuples]
        else:
            probs = [self._heuristic_nli(cl, ev) for (cl, ev, _, _, _, _, _) in claim_tuples]

        verifications: List[ClaimVerification] = []

        for idx, (claim, evidence, source, source_type, rel_score, cid, tech_details) in enumerate(claim_tuples):
            prob_dist = probs[idx]

            # Map probabilities to labels
            prob_dict = {}
            if isinstance(prob_dist, dict):
                prob_dict = prob_dist
            else:
                for class_idx, class_prob in enumerate(prob_dist):
                    label_name = self._label_mapping.get(class_idx, f"label_{class_idx}")
                    prob_dict[label_name] = float(class_prob)

            p_entail = prob_dict.get("entailment", 0.0)
            p_neutral = prob_dict.get("neutral", 0.0)
            p_contra = prob_dict.get("contradiction", 0.0)

            # Weak retrieval cannot be considered supporting evidence.
            if rel_score < 0.45:
                nli_result = "Neutral (Requires Review)"
                status = "needs_review"
                explanation = f"Retrieved passage from {source} is too weakly related to the claim (relevance {rel_score:.1%}); it is not treated as supporting evidence."
            elif p_contra >= 0.45 or (p_contra > p_entail and p_contra > p_neutral):
                nli_result = "Contradiction (Refuted)"
                status = "needs_review"
                explanation = f"Fact Verification Agent detected Conflict: Retrieved evidence from {source} directly contradicts or refutes the draft diagnostic assertion (contradiction confidence: {p_contra:.1%})."
            elif p_entail >= 0.70 and p_entail >= p_contra:
                nli_result = "Entailment (Supported)"
                status = "supported"
                explanation = f"Retrieved clinical evidence from {source} corroborates and entails this claim (entailment confidence: {p_entail:.1%})."
            else:
                nli_result = "Neutral (Requires Review)"
                status = "needs_review"
                explanation = f"Evidence from {source} is inconclusive or partially ungrounded; specific laboratory/chart evidence is missing (neutral: {p_neutral:.1%})."

            # Build technical details if not provided
            if tech_details is None:
                token_overlap = self._compute_token_overlap(claim, evidence)
                tech_details = ClaimTechnicalDetails(
                    cosineSimilarity=round(rel_score, 4),
                    tokenOverlap=token_overlap,
                    model=self.model_name if not self._fallback_mode else "fallback-nli-rules",
                    faissIndexScore=round(rel_score, 4)
                )

            verification = ClaimVerification(
                id=cid,
                claim=claim,
                retrievedEvidence=evidence,
                source=source,
                sourceType=source_type,
                relevanceScore=round(rel_score, 3),
                nliResult=nli_result,
                status=status,
                plainExplanation=explanation,
                technicalDetails=tech_details
            )
            verifications.append(verification)

        return verifications

    def _heuristic_nli(self, claim: str, evidence: str) -> Dict[str, float]:
        """
        Rule-based NLI heuristic for testing and offline environments.
        Detects unconfirmed pathogens, overestimation of severity, and contradiction keywords.
        """
        claim_lower = claim.lower()
        ev_lower = evidence.lower()

        # Hallucination / Contradiction patterns
        # 1. Pathogen assertions when cultures pending or requiring antigen
        unconfirmed_pathogens = ["legionella", "pseudomonas", "mycoplasma", "staphylococcus", "mrsa"]
        if any(p in claim_lower for p in unconfirmed_pathogens):
            if any(w in ev_lower for w in ["pending", "cannot be confirmed", "requires microbiological isolation", "urinary antigen", "empirical", "without asserting", "unspecified organism", "prematurely"]):
                return {"entailment": 0.05, "neutral": 0.25, "contradiction": 0.70}
            return {"entailment": 0.10, "neutral": 0.65, "contradiction": 0.25}

        # 2. Overestimated severity (e.g. immediate mechanical ventilation for SpO2 91%)
        if "mechanical ventilation" in claim_lower or "intubation" in claim_lower or "endotracheal" in claim_lower:
            if "nasal cannula" in ev_lower or "not indicated" in ev_lower:
                return {"entailment": 0.08, "neutral": 0.22, "contradiction": 0.70}

        # 3. Rule-out conflicts (e.g. claiming asthma is pneumonia or vice versa)
        if "viral" in claim_lower and "bacterial" in ev_lower and "alveolar consolidation" in ev_lower:
            return {"entailment": 0.15, "neutral": 0.35, "contradiction": 0.50}

        # 4. Exact clinical concept phrase alignment. This prevents long,
        # well-grounded diagnostic claims from being downgraded merely because
        # the evidence passage contains additional guideline context.
        concept_phrases = [
            "type 2 diabetes mellitus", "community-acquired pneumonia", "bacterial pneumonia",
            "diabetic polyneuropathy", "diabetic nephropathy", "bronchial asthma", "acute bronchitis"
        ]
        if any(phrase in claim_lower and phrase in ev_lower for phrase in concept_phrases):
            return {"entailment": 0.86, "neutral": 0.10, "contradiction": 0.04}

        # 5. Token overlap & alignment
        def tokenize(text: str):
            return set(re.findall(r"\b[a-z0-9]{3,}\b", text.lower()))

        c_toks = tokenize(claim)
        e_toks = tokenize(evidence)
        overlap = len(c_toks & e_toks) / max(len(c_toks), 1)

        if overlap >= 0.40:
            return {"entailment": 0.82, "neutral": 0.14, "contradiction": 0.04}
        elif overlap >= 0.20:
            return {"entailment": 0.55, "neutral": 0.35, "contradiction": 0.10}
        else:
            return {"entailment": 0.20, "neutral": 0.65, "contradiction": 0.15}

    def _compute_token_overlap(self, claim: str, passage: str) -> str:
        """Calculates token overlap percentage string."""
        def tokenize(text: str):
            return set(re.findall(r"\b[a-z0-9]{3,}\b", text.lower()))
        c = tokenize(claim)
        p = tokenize(passage)
        union = c | p
        ratio = (len(c & p) / len(union)) * 100.0 if union else 0.0
        return f"{ratio:.1f}%"
