import os
import json
import functools
import logging
import re
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple

from server.config import settings
from server.models import ICD11Hierarchy, ICD11CodingData, AlternativeCodeData
from server.services.clinical_safety_gate import evidence_gate, note_support_score
from server.services.diagnosis_extractor import strip_unconfirmed_pathogens
from server.services.icd11_online import OnlineICD11Client, online_enabled

logger = logging.getLogger("medagent.icd11_service")

# ICD-11 MMS chapters, keyed by the first two characters of the code.
CHAPTERS: List[Tuple[str, str, str]] = [
    ("1A", "1H", "01 Certain infectious or parasitic diseases"),
    ("2A", "2F", "02 Neoplasms"),
    ("3A", "3C", "03 Diseases of the blood or blood-forming organs"),
    ("4A", "4B", "04 Diseases of the immune system"),
    ("5A", "5D", "05 Endocrine, nutritional or metabolic diseases"),
    ("6A", "6E", "06 Mental, behavioural or neurodevelopmental disorders"),
    ("7A", "7B", "07 Sleep-wake disorders"),
    ("8A", "8E", "08 Diseases of the nervous system"),
    ("9A", "9E", "09 Diseases of the visual system"),
    ("AA", "AC", "10 Diseases of the ear or mastoid process"),
    ("BA", "BE", "11 Diseases of the circulatory system"),
    ("CA", "CB", "12 Diseases of the respiratory system"),
    ("DA", "DE", "13 Diseases of the digestive system"),
    ("EA", "EK", "14 Diseases of the skin"),
    ("FA", "FC", "15 Diseases of the musculoskeletal system or connective tissue"),
    ("GA", "GC", "16 Diseases of the genitourinary system"),
    ("HA", "HA", "17 Conditions related to sexual health"),
    ("JA", "JB", "18 Pregnancy, childbirth or the puerperium"),
    ("KA", "KB", "19 Certain conditions originating in the perinatal period"),
    ("LA", "LD", "20 Developmental anomalies"),
    ("MA", "MG", "21 Symptoms, signs or clinical findings, not elsewhere classified"),
    ("NA", "NF", "22 Injury, poisoning or certain other consequences of external causes"),
    ("PA", "PL", "23 External causes of morbidity or mortality"),
    ("QA", "QF", "24 Factors influencing health status or contact with health services"),
    ("RA", "RA", "25 Codes for special purposes"),
]

_STOP = {"the", "and", "with", "of", "in", "or", "due", "to", "for", "a", "an", "on", "by", "type", "unspecified", "other", "not", "elsewhere", "classified"}


def chapter_for_code(code: str) -> str:
    p = (code or "")[:2].upper()
    for lo, hi, name in CHAPTERS:
        if lo <= p <= hi:
            return name
    return "Not assigned"


def _stem(tok: str) -> str:
    t = tok.lower().replace("ae", "e").replace("oe", "e")
    for suf in ("ies", "ic", "es", "s"):
        if t.endswith(suf) and len(t) - len(suf) >= 4:
            return t[: -len(suf)] + ("y" if suf == "ies" else "")
    return t


class ICD11LookupService:
    """ICD-11 MMS terminology resolver for ANY diagnosis.

    Sources (best first): WHO ICD-11 API / NLM Clinical Tables (live, cached) -> curated local
    list (offline fallback). Every code is then passed through the evidence-aware coding gate.
    """

    def __init__(self, snapshot_path: Optional[str] = None, online: Optional[bool] = None,
                 online_client: Optional[OnlineICD11Client] = None):
        data_dir = Path(__file__).resolve().parent.parent / "data" / "icd11"
        if snapshot_path is None:
            snapshot_path = str(data_dir / "icd11_mms_snapshot.json")
        self.snapshot_path = snapshot_path
        self.extended_path = str(data_dir / "icd11_extended_terms.tsv")
        self.entities: Dict[str, Any] = {}
        self._terms: List[Tuple[str, str, str, str, set]] = []  # code, raw term, kind, normalized, stems
        self._online_flag = online
        self._online = online_client
        self._load_snapshot()
        self._load_extended_terms()
        self._build_index()

    # ---------------------------------------------------------------- loading
    def _load_snapshot(self):
        if not os.path.exists(self.snapshot_path):
            raise FileNotFoundError(f"ICD-11 snapshot not found at {self.snapshot_path}")
        with open(self.snapshot_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        self.entities = data.get("entities", {})
        for e in self.entities.values():
            e.setdefault("_source", "Local curated snapshot")

    def _load_extended_terms(self):
        """Merge the broad curated TSV. Existing snapshot entities keep their title/hierarchy and gain synonyms."""
        if not os.path.exists(self.extended_path):
            return
        with open(self.extended_path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.rstrip("\n")
                if not line or line.startswith("#"):
                    continue
                parts = line.split("|")
                if len(parts) < 2:
                    continue
                code, title = parts[0].strip(), parts[1].strip()
                syns = [s.strip() for s in (parts[2].split(";") if len(parts) > 2 else []) if s.strip()]
                if code in self.entities:
                    inc = self.entities[code].setdefault("inclusion", [])
                    for s in syns:
                        if s.lower() not in [i.lower() for i in inc]:
                            inc.append(s)
                    continue
                self.entities[code] = {
                    "code": code, "title": title,
                    "definition": f"ICD-11 MMS category {code}: {title}.",
                    "hierarchy": {"chapter": chapter_for_code(code), "block": "See WHO ICD-11 browser",
                                  "category": title, "specificCode": code, "codeTitle": title},
                    "inclusion": syns, "exclusion": [], "alternatives": [],
                    "_source": "Local curated snapshot",
                }
        logger.info("ICD-11 local terminology: %s entities", len(self.entities))

    def _build_index(self):
        self._terms = []
        for code, ent in self.entities.items():
            self._add_terms(code, ent)

    def _add_terms(self, code: str, ent: Dict[str, Any]):
        items = [(ent.get("title", ""), "title")]
        items += [(t, "inclusion") for t in (ent.get("inclusion") or [])]
        if ent.get("definition") and not str(ent["definition"]).startswith("ICD-11 MMS category"):
            items.append((ent["definition"], "definition"))
        for raw, kind in items:
            if not raw:
                continue
            norm = self._normalize(raw)
            self._terms.append((code, raw.lower(), kind, norm, self._stems(norm)))

    @property
    def online_client(self) -> Optional[OnlineICD11Client]:
        enabled = online_enabled() if self._online_flag is None else self._online_flag
        if not enabled:
            return None
        if self._online is None:
            self._online = OnlineICD11Client()
        return self._online

    # -------------------------------------------------------------- text utils
    @staticmethod
    def _tokens(text: str) -> set:
        return set(re.findall(r"\b[a-z0-9]{3,}\b", (text or "").lower()))

    @staticmethod
    def _stems(text: str) -> set:
        return {_stem(t) for t in re.findall(r"[a-z0-9]+", text) if (len(t) >= 3 or t.isdigit()) and t not in _STOP}

    @staticmethod
    def _normalize(text: str) -> str:
        text = (text or "").lower().replace("–", "-").replace("-", " ")
        text = re.sub(r"[^a-z0-9\s.]", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        aliases = {"cap": "community acquired pneumonia", "t2dm": "type 2 diabetes mellitus", "dm2": "type 2 diabetes mellitus"}
        return aliases.get(text, text)

    def iter_terms(self):
        """(code, lowercase term, kind) for every title/synonym/definition; used by the note scanner."""
        for code, raw, kind, _n, _s in self._terms:
            yield code, raw, kind

    # ----------------------------------------------------------------- search
    @staticmethod
    def _score(q_norm: str, q_stems: set, t_norm: str, t_stems: set, kind: str) -> float:
        if not q_norm or not t_norm:
            return 0.0
        if kind == "definition":
            inter = len(q_stems & t_stems)
            return round(min(0.5, 0.5 * inter / max(len(q_stems), 1)), 3) if inter >= 2 else 0.0
        if q_norm == t_norm:
            return 1.0
        if len(t_norm) <= 3:  # abbreviations only match exactly
            return 1.0 if re.search(rf"(?<![a-z0-9]){re.escape(t_norm)}(?![a-z0-9])", q_norm) and len(q_norm.split()) <= 2 else 0.0
        qn, tn = len(q_stems), len(t_stems)
        best = 0.0
        if re.search(rf"(?<![a-z0-9]){re.escape(t_norm)}s?(?![a-z0-9])", q_norm):        # term found inside the query
            best = max(best, 0.72 + 0.26 * (tn / max(qn, 1)))
        if re.search(rf"(?<![a-z0-9]){re.escape(q_norm)}s?(?![a-z0-9])", t_norm):        # query is a phrase inside the term
            best = max(best, 0.70 + 0.20 * (qn / max(tn, 1)))
        inter = len(q_stems & t_stems)
        if inter:
            partial = 0.65 * inter / max(qn, 1) + 0.35 * inter / max(tn, 1)
            # A shared word is not a match: if less than 60% of the query is covered (e.g. "diabetic ketoacidosis"
            # vs "type 2 diabetes"), cap below the acceptance threshold so a wrong sibling code is never offered.
            if inter / max(qn, 1) < 0.6:
                partial = min(partial, 0.45)
            best = max(best, partial)
        return round(min(best, 1.0), 3)

    def search_local(self, query: str, limit: int = 10) -> List[Dict[str, Any]]:
        q = self._normalize(query)
        qs = self._stems(q)
        best: Dict[str, Dict[str, Any]] = {}
        for code, raw, kind, tnorm, tstems in self._terms:
            s = self._score(q, qs, tnorm, tstems, kind)
            if s > 0 and (code not in best or s > best[code]["matchScore"]):
                ent = self.entities.get(code, {})
                best[code] = {"code": code, "title": ent.get("title", ""), "matchScore": s, "matchedTerm": raw,
                              "source": ent.get("_source", "Local curated snapshot")}
        return sorted(best.values(), key=lambda x: x["matchScore"], reverse=True)[:limit]

    def _register_online_entity(self, row: Dict[str, Any]) -> None:
        code = row["code"]
        if code in self.entities:
            self.entities[code]["_source"] = row["source"]  # confirmed by an official source
            return
        title = row["title"]
        self.entities[code] = {
            "code": code, "title": title,
            "definition": f"ICD-11 MMS category {code}: {title}.",
            "hierarchy": {"chapter": chapter_for_code(code), "block": "See WHO ICD-11 browser",
                          "category": title, "specificCode": code, "codeTitle": title},
            "inclusion": [], "exclusion": [], "alternatives": [], "_source": row["source"],
        }

    def search_online(self, query: str, limit: int = 8) -> List[Dict[str, Any]]:
        client = self.online_client
        if client is None:
            return []
        q = self._normalize(query)
        qs = self._stems(q)
        out = []
        for row in client.search(query, limit=limit):
            tnorm = self._normalize(row["title"])
            s = self._score(q, qs, tnorm, self._stems(tnorm), "title")
            if row.get("who_score"):
                s = max(s, min(0.95, float(row["who_score"])))
            if s <= 0:
                continue
            self._register_online_entity(row)
            out.append({"code": row["code"], "title": row["title"], "matchScore": round(s, 3),
                        "matchedTerm": row["title"].lower(), "source": row["source"], "_online": True})
        return out

    def search_codes(self, query: str, limit: int = 10, online: bool = True) -> List[Dict[str, Any]]:
        """Merged search. Official (online) results win near-ties so a stale local code never overrides WHO."""
        merged: Dict[str, Dict[str, Any]] = {}
        for r in self.search_local(query, limit=limit * 2):
            merged[r["code"]] = r
        if online:
            for r in self.search_online(query, limit=limit):
                cur = merged.get(r["code"])
                if cur is None or r["matchScore"] > cur["matchScore"]:
                    merged[r["code"]] = r
                else:
                    cur["source"], cur["_online"] = r["source"], True
        rows = sorted(merged.values(), key=lambda x: (x["matchScore"] + (0.10 if x.get("_online") else 0.0)), reverse=True)
        for r in rows:
            r.pop("_online", None)
        return rows[:limit]

    def get_code(self, code: str) -> Optional[Dict[str, Any]]:
        return self.entities.get(code)

    def get_hierarchy(self, code: str) -> Optional[ICD11Hierarchy]:
        entity = self.get_code(code)
        if not entity:
            return None
        h = entity.get("hierarchy", {})
        return ICD11Hierarchy(
            chapter=h.get("chapter", chapter_for_code(code)),
            block=h.get("block", "Not assigned"),
            category=h.get("category", "Not assigned"),
            specificCode=entity.get("code", code),
            codeTitle=entity.get("title", "Clinical condition"),
        )

    def resolve_code_from_terminology(self, diagnostic_text: str) -> Dict[str, Any]:
        """Terminology-only resolution (no clinical coding decision); local list only, deterministic."""
        candidates = self.search_codes(diagnostic_text, limit=5, online=False)
        return {"query": diagnostic_text, "candidates": candidates, "status": "ok" if candidates else "not_found"}

    def get_alternatives(self, code: str, evidence_relevance: float = 0.0,
                         other_candidates: Optional[List[Dict[str, Any]]] = None) -> List[AlternativeCodeData]:
        entity = self.get_code(code)
        alternatives: List[AlternativeCodeData] = []
        if entity:
            for alt in entity.get("alternatives", []) or []:
                base = float(alt.get("baseScore", 0.0))
                score = round(min(1.0, base * 0.4 + evidence_relevance * 0.6), 3)
                alternatives.append(AlternativeCodeData(
                    code=alt.get("code", "N/A"), title=alt.get("title", ""), matchScore=score,
                    rationale=alt.get("rationale", "Alternative candidate; requires human review.")))
        seen = {a.code for a in alternatives} | {code}
        for c in other_candidates or []:
            if c["code"] in seen or len(alternatives) >= 4:
                continue
            seen.add(c["code"])
            alternatives.append(AlternativeCodeData(
                code=c["code"], title=c["title"], matchScore=round(c["matchScore"], 3),
                rationale="Other ICD-11 terminology candidate for the same diagnosis text; choose if the note supports a more specific/different concept."))
        return alternatives

    # ------------------------------------------------- evidence helper methods
    @staticmethod
    def _verification_score(matches: list) -> float:
        if not matches:
            return 0.0
        values = []
        for m in matches:
            status = str(getattr(m, "status", "")).lower()
            rel = float(getattr(m, "relevanceScore", 0.0) or 0.0)
            if status == "supported":
                values.append(0.70 + 0.30 * rel)
            elif status == "corrected":
                values.append(0.65 + 0.25 * rel)
            else:
                values.append(0.35 * rel)
        return max(values) if values else 0.0

    @staticmethod
    def _evidence_for_code(code: str, diagnosis_text: str, matches: list) -> tuple[list, float]:
        diagnosis_tokens = ICD11LookupService._tokens(diagnosis_text)
        accepted = []
        for m in matches or []:
            status = str(getattr(m, "status", "")).lower()
            relevance = float(getattr(m, "relevanceScore", 0.0) or 0.0)
            if status not in {"supported", "corrected"} or relevance < 0.45:
                continue
            # NOTE: the claim text is deliberately excluded - it always contains the diagnosis words, which would make
            # any unrelated corpus passage look relevant. Only the retrieved evidence itself may vouch for the code.
            ev_text = " ".join([
                str(getattr(m, "retrievedEvidence", "")),
                str(getattr(m, "source", "")), str(getattr(m, "sourceType", "")),
                str(getattr(m, "icdCode", "") or ""),
            ]).lower()
            ev_tokens = ICD11LookupService._tokens(ev_text)
            overlap = len(diagnosis_tokens & ev_tokens) / max(len(diagnosis_tokens), 1)
            explicit_code = str(getattr(m, "icdCode", "") or "") == code
            if explicit_code or overlap >= 0.20 or code.lower() in ev_text:
                accepted.append(m)
        max_rel = max((float(getattr(m, "relevanceScore", 0.0) or 0.0) for m in accepted), default=0.0)
        return accepted, max_rel

    def match_diagnosis_to_codes(self, diagnosis: str, evidence: Optional[list] = None) -> List[Dict[str, Any]]:
        return [c for c in self.search_codes(diagnosis, limit=10)
                if c["matchScore"] >= settings.ICD_MIN_TERMINOLOGY_MATCH]

    def _empty_result(self, *, title: str, definition: str, confidence: float, evidence: str, status: str,
                      alternatives: Optional[List[AlternativeCodeData]] = None, query: str = "") -> ICD11CodingData:
        return ICD11CodingData(
            suggestedCode="N/A", title=title, definition=definition, confidence=round(confidence),
            evidence=evidence, status=status,
            hierarchy=ICD11Hierarchy(chapter="Not assigned", block="Not assigned", category="Not assigned", specificCode="N/A", codeTitle=title),
            alternativeCodes=alternatives or [], diagnosisQuery=query or None,
        )

    # -------------------------------------------------------------- resolution
    def resolve_code(self, diagnostic_text: str, retrieval_matches=None, confidence_score: int = 0, raw_note: str = "",
                     extra_terms: Optional[List[str]] = None) -> ICD11CodingData:
        """Resolve any diagnosis to an ICD-11 code.

        Tiers: Verified (note + guideline evidence + terminology) > Provisional (terminology + note support, with or
        without guideline evidence) > Needs Review (no code offered, candidates listed) / Terminology Not Found.
        """
        diagnosis = self._normalize(strip_unconfirmed_pathogens(raw_note, diagnostic_text or ""))
        if not diagnosis:
            return self._empty_result(title="No diagnosis supplied", definition="No diagnostic impression was supplied for terminology resolution.",
                                      confidence=0, evidence="Clinical review required.", status="Needs Review")

        # Search the primary text, then any extra terms (e.g. differential / LLM synonyms) as fallbacks.
        candidates = self.match_diagnosis_to_codes(diagnosis, retrieval_matches)
        if not candidates:
            for extra in extra_terms or []:
                candidates = self.match_diagnosis_to_codes(self._normalize(extra), retrieval_matches)
                if candidates:
                    break
        if not candidates:
            weak = self.search_codes(diagnosis, limit=4)
            alts = [AlternativeCodeData(code=c["code"], title=c["title"], matchScore=round(c["matchScore"], 3),
                                        rationale="Weak terminology similarity; verify manually.") for c in weak]
            return self._empty_result(
                title="No matching ICD-11 concept",
                definition="The diagnosis was not found in the ICD-11 terminology sources that were reachable.",
                confidence=0,
                evidence=("Terminology lookup did not find a matching concept. Enable live lookup (ICD_ONLINE_LOOKUP / WHO API keys) "
                          "or search manually at https://icd.who.int/browse."),
                status="Terminology Not Found", alternatives=alts, query=diagnosis)

        verified_matches = [m for m in (retrieval_matches or []) if str(getattr(m, "status", "")).lower() in {"supported", "corrected"}]
        rows = []
        for cand in candidates[:6]:
            code = cand["code"]
            ent = self.get_code(code) or {}
            terms = [ent.get("title", "")] + list(ent.get("inclusion") or []) + [cand.get("matchedTerm", "")]
            accepted, max_rel = self._evidence_for_code(code, diagnosis, verified_matches)
            ns = note_support_score(raw_note, diagnosis, terms=terms)
            vs = self._verification_score(accepted)
            tm = cand["matchScore"]
            gate = evidence_gate(
                note=raw_note, diagnosis=diagnosis, confidence=confidence_score,
                verification_status="SUPPORTED" if accepted else "INSUFFICIENT_EVIDENCE",
                evidence_count=len(accepted), max_relevance=max_rel,
                note_support=ns, verification_score=vs, terminology_match=tm)
            # Provisional without guideline evidence: the note names the condition and the terminology matches.
            fallback_ok = (not gate["evidence_supported"] and ns >= settings.ICD_MIN_NOTE_SUPPORT and tm >= settings.ICD_MIN_TERMINOLOGY_MATCH)
            fallback_conf = round(min(79.0, 100 * (0.55 * ns + 0.45 * tm) * 0.88), 1)
            if gate["recommend_code"]:
                tier, conf = 3, gate["confidence"]
            elif gate["provisional_code"]:
                tier, conf = 2, gate["confidence"]
            elif fallback_ok:
                tier, conf = 1, fallback_conf
            else:
                tier, conf = 0, gate["confidence"]
            rows.append({"tier": tier, "conf": conf, "gate": gate, "cand": cand, "accepted": accepted, "rel": max_rel, "ns": ns, "vs": vs, "tm": tm})

        rows.sort(key=lambda r: (r["tier"], r["conf"], r["cand"]["matchScore"]), reverse=True)
        top = rows[0]
        cand, gate = top["cand"], top["gate"]
        entity = self.get_code(cand["code"])
        others = [r["cand"] for r in rows[1:]]

        if top["tier"] == 0 or not entity:
            alts = self.get_alternatives(cand["code"], 0.0, [cand] + others) if entity else []
            return self._empty_result(
                title="No evidence-supported ICD-11 code",
                definition="The diagnosis matched ICD-11 terminology, but the patient note did not support it strongly enough to assign a code automatically.",
                confidence=gate["confidence"],
                evidence=(f"Best terminology match: {cand['code']} ({cand['title']}), but the note does not clearly document it "
                          f"(note support={top['ns']:.2f}; negated, ruled-out or absent). Human clinical review is required."),
                status="Needs Review", alternatives=alts, query=diagnosis)

        status = "Verified" if top["tier"] == 3 else "Provisional"
        # Evidence that is only the auto-generated ICD-11 category entry is terminology, not clinical literature.
        entry_only = bool(top["accepted"]) and all(str(getattr(m, "source", "")).startswith("WHO ICD-11 MMS (") for m in top["accepted"])
        if entry_only:
            top["conf"] = min(top["conf"], 88.0)
        basis = ("guideline/literature evidence retrieved and verified" if top["accepted"] and not entry_only
                 else "supported by the WHO ICD-11 category entry only; no clinical literature retrieved (enable online lookup for PubMed evidence)" if entry_only
                 else "no matching guideline passage in the local corpus, so this is terminology + note-based only")
        evidence = (
            f"{status} ICD-11 match {entity['code']} ({entity['title']}) via {entity.get('_source', 'terminology lookup')}. "
            f"Coding confidence={top['conf']:.0f}%; note support={top['ns']:.0%}; terminology match={top['tm']:.0%}; "
            f"retrieval relevance={top['rel']:.0%}; verification={top['vs']:.0%} ({basis}). "
            f"{'' if status == 'Verified' else 'Clinician confirmation recommended before final coding.'}"
        ).strip()
        return ICD11CodingData(
            suggestedCode=entity["code"], title=entity["title"], definition=entity["definition"],
            confidence=round(top["conf"]), evidence=evidence, status=status,
            hierarchy=self.get_hierarchy(entity["code"]),
            alternativeCodes=self.get_alternatives(entity["code"], top["rel"], others),
            noteSupportScore=top["ns"], retrievalRelevanceScore=round(top["rel"], 3),
            verificationScore=round(top["vs"], 3), codingConfidence=round(top["conf"] / 100, 3),
            codeSource=entity.get("_source"), diagnosisQuery=diagnosis,
        )


@functools.lru_cache(maxsize=1)
def get_offline_lookup() -> "ICD11LookupService":
    """Shared local-only lookup used by note parsing (no network)."""
    return ICD11LookupService(online=False)
