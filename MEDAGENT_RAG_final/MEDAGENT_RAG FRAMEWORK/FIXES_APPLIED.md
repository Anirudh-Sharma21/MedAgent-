# MedAgent RAG - Fixes Applied

## Main result

The ICD-11 pipeline now separates terminology matching from clinical evidence validation and uses independent note-support, retrieval, verification, terminology-match, and coding-confidence signals.

For the regression pneumonia note, the API now returns:

- ICD-11: `CA01`
- Title: `Bacterial pneumonia`
- Status: `Verified`
- Coding confidence: approximately 85% in offline heuristic mode
- WHO hierarchy: populated
- Evidence: retrieved and verified
- Pending sputum culture: preserved; no pathogen-specific code is invented

## Backend changes

- Reworked `server/services/icd11_service.py` into a reusable terminology resolver.
- Added terminology-only resolution for unit tests and tooling.
- Added graduated `Verified` / `Provisional` / `Needs Review` / `Terminology Not Found` behavior.
- Added configurable ICD thresholds in `server/config.py` and `.env.example`.
- Separated note support, retrieval relevance, verification, terminology match, and coding confidence.
- Improved retrieval with lexical/diagnostic phrase reranking.
- Added a NumPy fallback when FAISS is unavailable.
- Improved deterministic NLI with exact clinical-concept matching.
- Prevented unconfirmed pathogen assertions from being treated as confirmed diagnoses.
- Improved self-correction so corrected diagnostic claims become the downstream coding input.
- Limited self-correction to primary/high-risk diagnostic claims instead of repeatedly processing every low-level finding.
- Added portable offline behavior so `OFFLINE_MODE=true` does not attempt external LLM calls.
- Added `fhir.resources` to backend requirements.
- Added a standards-shaped FHIR fallback for minimal environments without `fhir.resources`.
- Removed the hard-coded Windows Hugging Face cache path.

## Frontend changes

- ICD status now distinguishes Verified, Provisional, Needs Review, and Terminology Not Found.
- Grounding scores are displayed transparently when returned by the backend.
- The UI no longer labels every non-Verified result as “no verified code”.

## Tests

Offline deterministic test run:

`24 passed, 1 skipped`

The one skipped test is the strict `fhir.resources` test because that dependency is not installed in the execution environment; it is now declared in `server/requirements.txt`.

Frontend TypeScript check:

`npx tsc --noEmit` passed.

The Vite production build could not be completed from the uploaded `node_modules` because its optional Rollup Linux native dependency is missing. A clean `npm install` in a normal development environment is required before `vite build`.
