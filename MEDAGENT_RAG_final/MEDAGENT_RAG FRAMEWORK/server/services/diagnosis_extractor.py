"""General (non-demo) diagnosis extraction from free-text clinical notes.

Works with any condition: it (1) reads explicit diagnostic statements ("Assessment: ...",
"diagnosed with ...", "impression is ..."), then (2) scans the note for affirmed mentions of
any known condition/synonym, ignoring negated / ruled-out / family-history mentions.
"""
import re
from typing import Dict, List, Optional, Tuple

NEG_BEFORE = re.compile(
    r"\b(?:no|not|denies|denied|without|negative for|absence of|absent|free of|"
    r"no (?:clear |definite |obvious |signs? of |history of |evidence of |suspicion of )+|"
    r"ruled out|rule out|r/o|excluded|exclude|unlikely|never had|no known|no prior|"
    r"family history of|fh of|mother had|father had|screen(?:ing)? for)\b"
    r"(?:(?!consistent with|suggestive of|compatible with|\bshows?\b|demonstrates?|\bbut\b|however|although|which|,|\bwith\b(?! no)).){0,50}$",
    re.I,
)
NEG_AFTER = re.compile(r"^[^.;\n]{0,25}\b(?:was|is|were|are)?\s*(?:ruled out|excluded|negative|not (?:seen|present|found)|unlikely)\b", re.I)
UNCERTAIN_BEFORE = re.compile(
    r"\b(?:suspected|suspect|possible|probable|likely|query|\?|consistent with|suggestive of|"
    r"concerning for|cannot exclude|differential|vs\.?|versus|may be|could be|question of)\b[^.;\n]{0,40}$", re.I)

STATEMENT_PATTERNS = [
    r"(?:final|primary|principal|working|admitting|discharge|clinical|provisional)?\s*(?:diagnos[ie]s|dx|impression|assessment)\s*(?:is|was|of)?\s*[:\-–]\s*(?P<d>[^\n]+)",
    r"(?:clinical )?impression\s+(?:is|was|of)\s+(?P<d>[^.\n]+)",
    r"(?:diagnosed with|diagnosis of|known case of|known to have|history of|k/c/o|c/o known)\s+(?P<d>[^.;\n]+)",
    r"(?:consistent with|suggestive of|compatible with|likely|suspected|probable|presumed)\s+(?P<d>[^.;\n]+)",
    r"(?:a/p|assessment and plan|a&p)\s*[:\-]\s*(?P<d>[^\n]+)",
    r"^\s*\d+[.)]\s*(?P<d>[A-Za-z][^\n]{3,80})$",   # numbered problem list
]

SYMPTOM_PREFIXES = ("MA", "MB", "MC", "MD", "ME", "MF", "MG")  # ICD-11 ch.21 symptoms/signs
_SPLIT = re.compile(r"\s*(?:,|;|\band\b|\bwith\b|\bsecondary to\b|\bdue to\b|/|\bplus\b|\bcomplicated by\b|\bwith no\b)\s*", re.I)
_LEAD = re.compile(r"^(?:a|an|the|acute on chronic|likely|probable|possible|suspected|suspicion of|presumed|"
                   r"consistent with|suggestive of|clinical|new onset|newly diagnosed|known|history of|hx of|"
                   r"diagnosis of|impression of|of|is|was)\s+", re.I)
PATHOGENS = ["legionella", "pseudomonas", "mycoplasma", "staphylococcus", "streptococcus", "mrsa", "klebsiella",
             "haemophilus", "chlamydia", "pneumocystis", "aspergillus"]


def _sentences(note: str) -> List[Tuple[int, str]]:
    out, pos = [], 0
    for m in re.finditer(r"[^.\n;]+[.\n;]?", note):
        out.append((m.start(), m.group(0)))
    return out


def clean_phrase(p: str) -> str:
    p = re.sub(r"\([^)]*\)", " ", p)
    p = re.sub(r"\s+", " ", p).strip(" .:-–")
    for _ in range(3):
        n = _LEAD.sub("", p)
        if n == p:
            break
        p = n
    return p.strip(" .:-–")


def split_candidates(fragment: str) -> List[str]:
    parts = [clean_phrase(x) for x in _SPLIT.split(fragment)]
    return [x for x in parts if 3 <= len(x) <= 80]


def mention_status(note: str, start: int, end: int) -> str:
    """affirmed | uncertain | negated for the mention at note[start:end]."""
    ls = max(note.rfind(".", 0, start), note.rfind("\n", 0, start), note.rfind(";", 0, start)) + 1
    before = note[ls:start]
    after = note[end:end + 40]
    if NEG_BEFORE.search(before) or NEG_AFTER.search(after):
        return "negated"
    if UNCERTAIN_BEFORE.search(before):
        return "uncertain"
    return "affirmed"


def find_term(note: str, term: str) -> List[Tuple[int, int]]:
    """Word-boundary matches. Terms of <=3 letters (abbreviations) must be UPPERCASE in the note."""
    t = term.strip()
    if not t:
        return []
    if len(t) <= 3 and " " not in t:
        pat = re.compile(rf"(?<![A-Za-z0-9]){re.escape(t.upper())}(?![A-Za-z0-9])")
        return [(m.start(), m.end()) for m in pat.finditer(note)]
    pat = re.compile(rf"(?<![A-Za-z0-9]){re.escape(t)}s?(?![A-Za-z0-9])", re.I)
    return [(m.start(), m.end()) for m in pat.finditer(note)]


def best_mention_status(note: str, terms: List[str]) -> Tuple[str, int]:
    """Strongest status across all terms ('affirmed' > 'uncertain' > 'negated' > 'absent') and count."""
    rank = {"affirmed": 3, "uncertain": 2, "negated": 1, "absent": 0}
    best, count = "absent", 0
    for t in terms:
        for s, e in find_term(note, t):
            st = mention_status(note, s, e)
            count += 1 if st != "negated" else 0
            if rank[st] > rank[best]:
                best = st
    return best, count


def strip_unconfirmed_pathogens(note: str, diagnosis: str) -> str:
    """Never let an unconfirmed organism reach the coding query (culture pending etc.)."""
    n, out = (note or "").lower(), diagnosis
    for p in PATHOGENS:
        if re.search(rf"\b{p}\b", out, re.I):
            confirmed = re.search(rf"\b(?:confirmed|positive|isolated|detected|grew|growth of)\b[^.\n]{{0,80}}\b{p}\b|\b{p}\b[^.\n]{{0,80}}\b(?:confirmed|positive|isolated|detected)\b", n)
            if not confirmed or re.search(rf"\b{p}\b[^.\n]{{0,60}}\b(?:pending|awaited|not (?:yet )?confirmed)\b", n):
                out = re.sub(rf"\b{p}(?: pneumophila| aeruginosa| pneumoniae| aureus)?\b", "", out, flags=re.I)
                out = re.sub(r"\s{2,}", " ", out).strip(" ,.-")
    return out


_MEDICAL_SHAPE = re.compile(
    r"(itis|osis|iasis|emia|aemia|pathy|oma\b|algia|plegia|paresis|penia|cytosis|rrhea|rrhoea|ectasis|stenosis|sclerosis|"
    r"syndrome|disease|disorder|failure|infection|fever|deficiency|insufficiency|infarct|ischemi|ischaemi|hernia|fracture|"
    r"ulcer|cancer|carcinoma|tumou?r|neoplasm|dysfunction|attack|arrest|shock|injury|sepsis|asthma|diabetes|hypertension|"
    r"pneumonia|migraine|epilepsy|stroke|angina|anemia|anaemia|allergy|dermatitis|eczema|psoriasis|gout|arthritis)", re.I)


class DiagnosisExtractor:
    """`lookup` must expose iter_terms() -> [(code, term, kind)] and search_codes(text, limit)."""

    def __init__(self, lookup):
        self.lookup = lookup

    def _resolves(self, phrase: str) -> Optional[Dict]:
        hits = self.lookup.search_codes(phrase, limit=1, online=False)
        if hits and hits[0]["matchScore"] >= 0.6:
            return hits[0]
        return None

    def statements(self, note: str) -> List[Tuple[str, str]]:
        """Explicit diagnostic statements -> [(phrase, status)] in document order."""
        found = []
        for pos, sent in _sentences(note):
            for pat in STATEMENT_PATTERNS:
                for m in re.finditer(pat, sent, re.I | re.M):
                    frag = m.group("d")
                    lead = sent[:m.start("d")]
                    base_status = "uncertain" if re.search(r"consistent|suggestive|compatible|likely|suspected|probable|presumed", lead, re.I) else "affirmed"
                    if NEG_BEFORE.search(lead):
                        continue
                    for cand in split_candidates(frag):
                        s0 = note.find(cand, pos)
                        status = mention_status(note, s0, s0 + len(cand)) if s0 >= 0 else base_status
                        if status == "negated":
                            continue
                        found.append((cand, "uncertain" if base_status == "uncertain" else status))
        seen, uniq = set(), []
        for c, s in found:
            k = c.lower()
            if k not in seen:
                seen.add(k)
                uniq.append((c, s))
        return uniq

    def scan_lexicon(self, note: str) -> List[Dict]:
        """Every known condition mentioned in the note (non-negated), ranked."""
        by_code: Dict[str, Dict] = {}
        for code, term, kind in self.lookup.iter_terms():
            if kind == "definition":
                continue
            for s, e in find_term(note, term):
                st = mention_status(note, s, e)
                if st == "negated":
                    continue
                row = by_code.setdefault(code, {"code": code, "term": term, "status": st, "count": 0, "len": 0, "first": s})
                row["count"] += 1
                if len(term) > row["len"]:
                    row["term"], row["len"] = term, len(term)
                if st == "affirmed":
                    row["status"] = "affirmed"
                row["first"] = min(row["first"], s)
        rows = list(by_code.values())

        def rank(r):
            symptom = r["code"].startswith(SYMPTOM_PREFIXES)
            return (0 if symptom else 1, 1 if r["status"] == "affirmed" else 0, r["len"], r["count"], -r["first"])
        rows.sort(key=rank, reverse=True)
        # drop entities whose matched term is fully contained in a longer matched term (e.g. "diabetes" inside "type 2 diabetes")
        pruned = []
        for r in rows:
            if any(r is not o and r["term"] != o["term"] and r["term"] in o["term"] for o in rows):
                continue
            pruned.append(r)
        return pruned

    def extract(self, note: str) -> Dict:
        """Return {'primary': str|None, 'alternatives': [str], 'basis': str}."""
        note = note or ""
        stmts = self.statements(note)
        for phrase, status in stmts:
            if self._resolves(phrase):
                alts = [p for p, _ in stmts if p != phrase][:4]
                return {"primary": strip_unconfirmed_pathogens(note, phrase) or phrase, "alternatives": alts, "basis": f"explicit diagnostic statement ({status})"}
        lex = self.scan_lexicon(note)
        # An explicit "Assessment: X" beats a mere symptom mention (e.g. cough) even if X is not in the local list;
        # the live ICD-11 lookup can still resolve X.
        medical_stmt = next(((p, st) for p, st in stmts if _MEDICAL_SHAPE.search(p) and st != "negated"), None)
        if stmts and (not lex or lex[0]["code"].startswith(SYMPTOM_PREFIXES)):
            return {"primary": stmts[0][0], "alternatives": [p for p, _ in stmts[1:5]] + [r["term"] for r in lex[:2]],
                    "basis": f"explicit diagnostic statement ({stmts[0][1]})"}
        if medical_stmt and lex:
            # Clinician wrote a specific diagnosis we don't have locally (e.g. "diabetic ketoacidosis"): keep their
            # wording as the query (the live lookup can resolve it); nearby known conditions remain as fallbacks.
            return {"primary": medical_stmt[0], "alternatives": [r["term"] for r in lex[:3]],
                    "basis": f"explicit diagnostic statement ({medical_stmt[1]})"}
        if lex:
            top = lex[0]
            alts = [r["term"] for r in lex[1:5]]
            return {"primary": top["term"], "alternatives": alts, "basis": f"condition named in note ({top['status']})"}
        if stmts:
            return {"primary": stmts[0][0], "alternatives": [p for p, _ in stmts[1:5]], "basis": "explicit diagnostic statement (unrecognised term)"}
        return {"primary": None, "alternatives": [], "basis": "no diagnosis identified"}
