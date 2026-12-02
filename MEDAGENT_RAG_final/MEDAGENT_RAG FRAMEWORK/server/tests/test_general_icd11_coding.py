"""Regression tests proving ICD-11 coding works for arbitrary (non-demo) clinical notes."""
import pytest

from server.orchestrator import SelfCorrectionOrchestrator
from server.services.diagnosis_extractor import DiagnosisExtractor, find_term, mention_status
from server.services.icd11_online import OnlineICD11Client
from server.services.icd11_service import ICD11LookupService, get_offline_lookup


@pytest.fixture(scope="module")
def orch():
    return SelfCorrectionOrchestrator()


CASES = [
    ("32-year-old female with recurrent throbbing unilateral headache, photophobia, nausea and visual aura. Assessment: migraine with aura.", "8A80"),
    ("19-year-old male with RLQ pain, nausea, fever. Tenderness at McBurney's point. Impression: acute appendicitis.", "DB10"),
    ("72-year-old male with orthopnea, leg edema and EF 30%. Diagnosis: congestive heart failure.", "BD10"),
    ("28-year-old female with dysuria and frequency. Urinalysis positive for nitrites. Diagnosed with urinary tract infection.", "GC08"),
    ("58-year-old male. BP 162/98 on repeat. Assessment: essential hypertension, uncontrolled.", "BA00"),
    ("41-year-old woman with low mood, anhedonia and insomnia for 6 weeks. Diagnosis: major depressive disorder.", "6A70"),
    ("70 yo male with palpitations. ECG with absent P waves consistent with atrial fibrillation. HR 118 bpm.", "BC81"),
    ("55 yo man with acute painful swollen first MTP joint. Uric acid 9.1. Diagnosis: gout.", "FA25"),
    ("60 yo with chronic cough and exertional dyspnea, 40 pack-year smoker. Spirometry FEV1/FVC 0.62. Diagnosis: COPD.", "CA22"),
    ("45 yo female with fatigue, weight gain, cold intolerance. TSH 14. Diagnosed with hypothyroidism.", "5A00"),
    ("23 yo with seasonal sneezing, itchy eyes and rhinorrhea. Impression: allergic rhinitis.", "CA08.0"),
    ("66 yo with sudden right hemiparesis and aphasia. CT shows acute infarct. Diagnosis: ischemic stroke.", "8B11"),
    ("30 yo male with abdominal pain and bloody diarrhea for weeks. Colonoscopy: continuous colitis. Diagnosis: ulcerative colitis.", "DD71"),
    ("52 yo with RUQ pain after fatty meals, ultrasound shows gallstones. Diagnosis: cholelithiasis.", "DC11"),
]


@pytest.mark.parametrize("note,expected", CASES)
def test_any_diagnosis_gets_a_real_code(orch, note, expected):
    icd = orch.process(note)["icd11"]
    assert icd.suggestedCode == expected, icd.evidence
    assert icd.status in {"Verified", "Provisional"}
    assert icd.hierarchy.chapter != "Not assigned"
    assert icd.title


def test_negated_diagnosis_is_not_coded(orch):
    note = "45-year-old male with cough. No evidence of pneumonia on chest x-ray. Lungs clear. Assessment: acute bronchitis."
    icd = orch.process(note)["icd11"]
    assert icd.suggestedCode != "CA01"
    assert icd.suggestedCode == "CA42"


def test_ruled_out_and_family_history_ignored():
    ex = DiagnosisExtractor(get_offline_lookup())
    note = "Chest pain. MI ruled out by serial troponins. Family history of diabetes. Assessment: gastro-oesophageal reflux disease."
    out = ex.extract(note)
    assert out["primary"].lower().startswith("gastro")


def test_abbreviations_need_uppercase():
    assert find_term("the patient was seen in the ms clinic", "MS") == []
    assert find_term("known MS since 2019", "MS")


def test_mention_status():
    note = "Denies asthma. Suspected pneumonia."
    s, e = find_term(note, "asthma")[0]
    assert mention_status(note, s, e) == "negated"
    s, e = find_term(note, "pneumonia")[0]
    assert mention_status(note, s, e) == "uncertain"


def test_unrecognised_condition_returns_candidates_not_crash(orch):
    icd = orch.process("Patient came for a visit today.")["icd11"]
    assert icd.suggestedCode == "N/A"
    assert icd.status in {"Terminology Not Found", "Needs Review"}


def test_unconfirmed_pathogen_not_coded():
    svc = ICD11LookupService(online=False)
    note = "Fever, cough, right lower lobe consolidation. Legionella culture pending. Clinical impression community-acquired pneumonia."
    r = svc.resolve_code("Legionella pneumonia", [], raw_note=note)
    assert "legionella" not in r.title.lower()
    assert r.suggestedCode in {"CA01", "N/A"}


# ---------------------------------------------------------------- online layer (mocked, no network)
class FakeClient(OnlineICD11Client):
    def __init__(self, rows):
        self._rows = rows

    def search(self, query, limit=8):
        return self._rows


def test_official_online_result_beats_local_near_tie():
    rows = [{"code": "ZZ99", "title": "Fabricated syndrome of tests", "who_score": 0.0, "source": "WHO ICD-11 API"}]
    svc = ICD11LookupService(online=True, online_client=FakeClient(rows))
    r = svc.resolve_code("fabricated syndrome of tests", [], raw_note="Assessment: fabricated syndrome of tests.")
    assert r.suggestedCode == "ZZ99"
    assert r.codeSource == "WHO ICD-11 API"
    assert r.hierarchy.chapter == "Not assigned" or r.hierarchy.specificCode == "ZZ99"


def test_condition_missing_locally_is_found_online():
    rows = [{"code": "1F23.0", "title": "Made-up rare disorder", "who_score": 0.0, "source": "NLM Clinical Tables (WHO ICD-11 MMS)"}]
    svc = ICD11LookupService(online=True, online_client=FakeClient(rows))
    r = svc.resolve_code("made-up rare disorder", [], raw_note="Diagnosis: made-up rare disorder.")
    assert r.suggestedCode == "1F23.0"
    assert r.hierarchy.chapter.startswith("01")


def test_nlm_response_parsing(monkeypatch, tmp_path):
    import server.services.icd11_online as mod
    monkeypatch.setattr(mod.settings, "ICD_ONLINE_LOOKUP", "true")
    monkeypatch.setattr(mod.settings, "WHO_ICD_CLIENT_ID", "")

    class R:
        def raise_for_status(self): pass
        def json(self): return [1, ["8A80"], None, [["8A80", "Migraine"]]]

    monkeypatch.setattr(mod.requests, "get", lambda *a, **k: R())
    c = OnlineICD11Client(cache_path=tmp_path / "c.json")
    out = c.search("migraine")
    assert out and out[0]["code"] == "8A80"
    assert (tmp_path / "c.json").exists()


def test_network_failure_falls_back_to_local(monkeypatch, tmp_path):
    import server.services.icd11_online as mod
    monkeypatch.setattr(mod.settings, "ICD_ONLINE_LOOKUP", "true")

    def boom(*a, **k):
        raise ConnectionError("no network")

    monkeypatch.setattr(mod.requests, "get", boom)
    svc = ICD11LookupService(online=True, online_client=OnlineICD11Client(cache_path=tmp_path / "c.json"))
    r = svc.resolve_code("migraine", [], raw_note="Assessment: migraine.")
    assert r.suggestedCode == "8A80"
    assert r.codeSource == "Local curated snapshot"


def test_sources_count_includes_terminology_source(orch):
    r = orch.process("32-year-old female with throbbing headache, photophobia and aura. Assessment: migraine with aura.")
    assert r["metrics"]["sourcesCount"] >= 1


@pytest.mark.parametrize("note,expected", CASES)
def test_every_coded_case_has_sources(orch, note, expected):
    r = orch.process(note)
    assert r["metrics"]["sourcesCount"] >= 1
    assert any(v.relevanceScore >= 0.45 for v in r["evidenceClaims"])


def test_irrelevant_corpus_passages_are_not_sources(orch):
    r = orch.process("19-year-old male with RLQ pain and fever. Impression: acute appendicitis.")
    relevant = [v for v in r["evidenceClaims"] if v.relevanceScore >= 0.45]
    assert relevant and all("appendicitis" in v.retrievedEvidence.lower() for v in relevant)


PUBMED_XML = """<PubmedArticleSet><PubmedArticle><MedlineCitation><PMID>12345</PMID><Article>
<Journal><Title>Test Journal</Title><JournalIssue><PubDate><Year>2024</Year></PubDate></JournalIssue></Journal>
<ArticleTitle>Guideline for acute appendicitis</ArticleTitle>
<Abstract><AbstractText>Acute appendicitis is diagnosed by right lower quadrant pain and imaging.</AbstractText></Abstract>
</Article></MedlineCitation></PubmedArticle></PubmedArticleSet>"""


def test_pubmed_passages_added_when_online(monkeypatch, tmp_path):
    import server.services.evidence_service as ev
    from server.services.evidence_service import DynamicEvidenceProvider

    class R:
        def __init__(self, payload=None, text=""):
            self._p, self.text = payload, text
        def raise_for_status(self): pass
        def json(self): return self._p

    def fake_get(url, params=None, timeout=None):
        return R({"esearchresult": {"idlist": ["12345"]}}) if "esearch" in url else R(text=PUBMED_XML)

    monkeypatch.setattr(ev.requests, "get", fake_get)
    prov = DynamicEvidenceProvider(get_offline_lookup(), cache_path=tmp_path / "p.json", pubmed=True)
    docs = prov.build("acute appendicitis")
    kinds = {d["sourceType"] for d in docs}
    assert {"WHO ICD-11", "PubMed"} <= kinds
    pm = [d for d in docs if d["sourceType"] == "PubMed"][0]
    assert "PMID:12345" in pm["source"]


def test_pubmed_failure_still_returns_icd_entry(monkeypatch, tmp_path):
    import server.services.evidence_service as ev
    from server.services.evidence_service import DynamicEvidenceProvider
    monkeypatch.setattr(ev.requests, "get", lambda *a, **k: (_ for _ in ()).throw(ConnectionError("x")))
    docs = DynamicEvidenceProvider(get_offline_lookup(), cache_path=tmp_path / "p.json", pubmed=True).build("gout")
    assert docs and docs[0]["sourceType"] == "WHO ICD-11"
