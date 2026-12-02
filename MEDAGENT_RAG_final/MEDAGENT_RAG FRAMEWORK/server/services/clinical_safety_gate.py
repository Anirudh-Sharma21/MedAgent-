"""Conservative, explainable evidence gate for clinical decision-support output."""
import re
from typing import Dict, Any

from server.config import settings
from server.services.diagnosis_extractor import best_mention_status


def confidence_label(score):
    try:
        value = float(score)
    except (TypeError, ValueError):
        return "Unknown"
    if value >= 80:
        return "High"
    if value >= 50:
        return "Moderate"
    return "Low"


def _has_negation(text: str, diagnosis_terms) -> bool:
    n = (text or "").lower()
    for term in diagnosis_terms:
        pattern = rf"\b(?:no|not|without|denies|negative for|no clear evidence of|no evidence of)\b[^.\n]{{0,80}}\b{re.escape(term)}\b"
        if re.search(pattern, n):
            return True
    return False


def _legacy_note_support(note: str, diagnosis: str):
    """Specialised anchors for pneumonia/asthma/diabetes/hypertension. Returns None for any other diagnosis."""
    n = (note or "").lower()
    d = (diagnosis or "").lower()
    if not n.strip() or not d.strip():
        return 0.0

    if "pneumonia" in d:
        if _has_negation(n, ["pneumonia"]):
            return 0.0
        if re.search(r"\b(?:community[- ]acquired|bacterial) pneumonia\b", n):
            return 1.0
        anchors = sum(bool(re.search(p, n)) for p in [
            r"\bconsolidation\b", r"\bcrackles?\b", r"\binfiltrate\b|\binfiltration\b",
            r"\b(?:productive|dry) cough\b", r"\bfever\b", r"\bdyspnea\b|\bshortness of breath\b",
            r"\bdullness to percussion\b", r"\bpleurisy\b"
        ])
        return min(1.0, 0.35 + 0.12 * anchors) if anchors else 0.0

    if "asthma" in d:
        if _has_negation(n, ["asthma", "wheezing", "wheeze"]):
            return 0.0
        anchors = sum(term in n for term in ("asthma", "wheezing", "wheeze", "peak expiratory flow", "pef", "bronchodilator"))
        return min(1.0, 0.45 + 0.15 * anchors) if anchors else 0.0

    if "diabetes" in d:
        if _has_negation(n, ["diabetes"]):
            return 0.0
        anchors = sum(term in n for term in ("diabetes", "hba1c", "fasting glucose", "fasting plasma glucose", "glucose"))
        return min(1.0, 0.45 + 0.15 * anchors) if anchors else 0.0

    if "hypertension" in d:
        if _has_negation(n, ["hypertension"]):
            return 0.0
        anchors = sum(term in n for term in ("hypertension", "blood pressure", "bp "))
        return min(1.0, 0.45 + 0.15 * anchors) if anchors else 0.0

    return None


def note_support_score(note: str, diagnosis: str, terms=None) -> float:
    """Estimate patient-note support independently from retrieval relevance."""
    n = (note or "").lower()
    d = (diagnosis or "").lower()
    if not n.strip() or not d.strip():
        return 0.0
    legacy = _legacy_note_support(note, diagnosis)
    if legacy is not None:
        if legacy == 0.0:      # negated / no anchors: never override
            return 0.0
        status, count = best_mention_status(note, [diagnosis] + [t for t in (terms or []) if t])
        explicit = min(1.0, 0.85 + 0.05 * min(count - 1, 3)) if status == "affirmed" else 0.0
        return max(legacy, explicit)
    # Generic path (any diagnosis): negation-aware mention of the diagnosis or any of its ICD synonyms.
    candidates = [diagnosis] + [t for t in (terms or []) if t]
    status, count = best_mention_status(note, candidates)
    if status == "affirmed":
        return min(1.0, 0.85 + 0.05 * min(count - 1, 3))
    if status == "uncertain":
        return 0.72
    if status == "negated":
        return 0.0
    # Not named verbatim: fall back to lexical overlap, capped so it can never look like an explicit diagnosis.
    stem = lambda w: w[:5]
    diagnosis_terms = {stem(w) for w in re.findall(r"\b[a-z]{4,}\b", d)}
    note_terms = {stem(w) for w in re.findall(r"\b[a-z]{4,}\b", n)}
    overlap = len(diagnosis_terms & note_terms) / max(len(diagnosis_terms), 1)
    return round(min(0.6, overlap), 3)


def evidence_gate(
    *,
    note,
    diagnosis,
    confidence,
    verification_status="",
    evidence_count=0,
    max_relevance=0.0,
    has_contradiction=False,
    note_support=None,
    verification_score=None,
    terminology_match=None,
) -> Dict[str, Any]:
    """Return an explainable graduated coding decision.

    `confidence` is retained for backward compatibility, but new callers should
    provide note_support, verification_score and terminology_match separately.
    """
    try:
        legacy_confidence = max(0.0, min(float(confidence), 100.0)) / 100.0
    except (TypeError, ValueError):
        legacy_confidence = 0.0

    ns = note_support if note_support is not None else note_support_score(note, diagnosis)
    rs = max(0.0, min(float(max_relevance or 0.0), 1.0))
    vs = verification_score if verification_score is not None else (1.0 if str(verification_status).upper() in {"SUPPORTED", "CORRECTED"} else 0.0)
    tm = terminology_match if terminology_match is not None else 1.0
    ns, vs, tm = [max(0.0, min(float(x), 1.0)) for x in (ns, vs, tm)]

    coding_confidence = (
        ns * 0.35 +
        rs * 0.30 +
        vs * 0.25 +
        tm * 0.10
    )
    # Preserve the old confidence when richer signals are unavailable.
    if note_support is None and verification_score is None and terminology_match is None:
        coding_confidence = min(coding_confidence, legacy_confidence) if legacy_confidence else coding_confidence

    status = (verification_status or "").upper()
    blocked_status = status in {"CONTRADICTED", "INSUFFICIENT_EVIDENCE", "UNSUPPORTED", "REJECTED"}
    blocked = (
        has_contradiction or blocked_status or
        evidence_count <= 0 or
        rs < settings.ICD_MIN_RETRIEVAL_SCORE or
        vs < settings.ICD_MIN_VERIFICATION_SCORE or
        ns < settings.ICD_MIN_NOTE_SUPPORT
    )

    recommend_code = (not blocked and coding_confidence >= settings.ICD_VERIFIED_CONFIDENCE)
    provisional_code = (not blocked and coding_confidence >= settings.ICD_PROVISIONAL_CONFIDENCE)

    return {
        "confidence": round(coding_confidence * 100, 1),
        "confidence_label": confidence_label(coding_confidence * 100),
        "note_support_score": round(ns, 3),
        "retrieval_relevance_score": round(rs, 3),
        "verification_score": round(vs, 3),
        "terminology_match_score": round(tm, 3),
        "coding_confidence": round(coding_confidence, 3),
        "evidence_supported": not blocked,
        "requires_review": blocked or not recommend_code,
        "recommend_code": recommend_code,
        "provisional_code": provisional_code,
        "status": "EVIDENCE_SUPPORTED" if recommend_code else ("PROVISIONAL" if provisional_code else "REVIEW_REQUIRED"),
    }
