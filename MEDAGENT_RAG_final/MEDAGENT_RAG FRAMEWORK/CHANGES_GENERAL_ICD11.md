# Why it only worked for demo cases, and what changed

## Root causes
1. `icd11_mms_snapshot.json` contained only 5 codes – any other diagnosis had no terminology match → `N/A`.
2. The offline note parser and evidence gate were hard-coded for pneumonia / asthma / diabetes / hypertension.
3. Evidence came from a 24-passage corpus; without a matching passage every non-demo case was blocked → `N/A`.
4. The UI "Demo Mode" always returned a sample case, and the code-details popup had pneumonia text hard-coded.
5. The self-correction loop "corrected" unrelated claims using irrelevant corpus passages.

## Fixes
- `services/icd11_online.py` (new): WHO ICD-11 API + NLM Clinical Tables lookup, cached, with failure fallback.
- `data/icd11/icd11_extended_terms.tsv` (new): ~150 curated conditions + synonyms/abbreviations (offline fallback).
- `services/icd11_service.py`: merged local+online search, stemming/synonym scoring, chapter derivation for any code, new
  Provisional tier (terminology + note support), candidates listed instead of a bare `N/A`.
- `services/diagnosis_extractor.py` (new): negation-aware general diagnosis extraction.
- `services/clinical_safety_gate.py`: generic negation-aware note support for any diagnosis.
- `agents/transcription_agent.py` + prompt: `primaryDiagnosis` field; general rule-based parser.
- `orchestrator.py`: codes `primaryDiagnosis`; no fake self-correction when no relevant evidence exists.
- Evidence matching no longer counts the claim's own words as evidence.
- Frontend: custom notes always use the live pipeline; details popup is generic; new fields typed.
- `tests/test_general_icd11_coding.py` (new): 14 non-demo diagnoses, negation, online layer (mocked).

## Known limitation / please verify
The original demo entries use CA01 (bacterial pneumonia), CA00 (viral pneumonia) and CA40 (acute bronchitis). In the WHO
ICD-11 MMS, pneumonia is CA40.x and acute bronchitis is CA42. These were left unchanged so your demo data/tests stay
consistent; when live lookup is on, the official WHO code is preferred. Check them at https://icd.who.int/browse.

## Sources = 0 fix (round 2)
- `services/evidence_service.py` (new): builds evidence for any diagnosis (ICD-11 entry + PubMed abstracts when online).
- Retrieval agent: `add_documents()` for on-demand passages; topical guard so unrelated corpus passages (e.g. pneumonia text for an
  appendicitis note) no longer count as sources; the non-semantic fallback embedder can no longer push a passage over the threshold.
- Orchestrator: adds a short "Diagnosis of X" claim, sorts by relevance, and skips pointless self-correction loops.
- `sourcesCount` now reflects relevant sources for every coded diagnosis.
