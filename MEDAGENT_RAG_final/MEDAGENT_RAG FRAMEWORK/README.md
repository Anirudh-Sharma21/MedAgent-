# MedAgent RAG – clinical note → ICD-11 coding (works for any note)

Multi-agent pipeline (transcription → retrieval → verification → self-correction → ICD-11 → FHIR) with a React UI.

## Run

```bash
# backend
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r server/requirements.txt
cp .env.example .env                                   # then edit (see below)
uvicorn server.main:app --reload --port 8000

# frontend (second terminal)
npm install
npm run dev                                            # http://localhost:3000, proxies /api to :8000
```

Quick check without the UI:

```bash
python -m server.cli "58 yo woman with morning stiffness and swollen MCP joints. Assessment: rheumatoid arthritis flare."
```

## How ICD-11 coding works now (any diagnosis)

1. **Diagnosis extraction** – with an LLM key (`GROQ/GEMINI/OPENAI/ANTHROPIC`) the model returns `primaryDiagnosis`.
   Without a key a rule-based extractor reads "Assessment/Impression/Diagnosis:", "diagnosed with…", etc., and scans the note for
   any known condition, ignoring negated, ruled-out and family-history mentions.
2. **Terminology lookup** (best source first)
   - WHO ICD-11 API (official; set `WHO_ICD_CLIENT_ID/SECRET`, free at https://icd.who.int/icdapi)
   - NLM Clinical Tables ICD-11 search (no key, used automatically)
   - Local curated list of ~150 common conditions (`server/data/icd11/`) – offline fallback only
   Online results are cached in `server/data/icd11/.online_cache.json`.
3. **Evidence gate** – status is `Verified` (note + guideline evidence + terminology), `Provisional`
   (note names the condition and terminology matches, but no guideline passage in the local corpus), `Needs Review`
   (note does not support it – e.g. negated) or `Terminology Not Found`. A code is shown whenever one is defensible.

4. **Evidence / sources for any diagnosis** (`services/evidence_service.py`) – for every note a passage is generated from the
   WHO ICD-11 category entry of the coded diagnosis, and (when online) up to 3 PubMed guideline/review abstracts are fetched via
   NCBI E-utilities (no key) and cached. These are added to the retrieval index on the fly, so Sources, verification and
   confidence work for any condition. ICD-entry-only evidence is capped at 88% confidence; PubMed/curated evidence can go higher.

**For best results:** set an LLM key (so notes that never state the diagnosis can still be interpreted) and keep
`ICD_ONLINE_LOOKUP=auto` so the WHO/NLM services cover the full classification. The local list is a fallback – always confirm
final codes at https://icd.who.int/browse.

## Tests

```bash
python -m pytest server/tests -q      # 66 tests, fully offline
```
