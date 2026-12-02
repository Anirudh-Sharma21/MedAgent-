# MedAgent RAG: Real Research Architecture & Implementation Plan

> **System Overview**: Transformation of MedAgent RAG from a frontend mock prototype into a functional, self-grounding, multi-agent clinical decision support and ICD-11 coding backend powered by Python, FastAPI, FAISS, Sentence-Transformers, Cross-Encoder NLI, and LLM orchestration with iterative self-correction (RGVR).

---

## 1. Backend Architecture (Python & FastAPI)

### Architectural Diagram
```
                     +----------------------------------+
                     |    Client (React / Vite UI)      |
                     +-----------------+----------------+
                                       | POST /api/analyze (Clinical Note)
                                       v
                     +----------------------------------+
                     |    FastAPI Pipeline Orchestrator |
                     |     (Self-Correction RGVR Loop)   |
                     +---+--------------------------+---+
                         |                          ^
     1. Draft Extraction |                          | 4. Iterative Critique &
        & Decomposition  v                          |    Re-Retrieval (if needed)
+------------------------------------+              |
| Clinical Transcription Agent (CTA) |              |
|  - SOAP Parsing & Vital Signs      |              |
|  - Atomic Claim Extraction         |              |
|  - Candidate ICD-11 Identification |              |
+-----------------+------------------+              |
                  |                                 |
     2. Candidate |                                 |
        Entities  v                                 |
+------------------------------------+              |
| Medical Knowledge Retrieval (MKRA) |              |
|  - Curated WHO ICD-11 MMS Index    |              |
|  - PubMed / Clinical Guidelines    |              |
|  - FAISS Vector Similarity (k=5)   |              |
|  - Knowledge Graph Traversal (Nx)  |              |
+-----------------+------------------+              |
                  |                                 |
     3. Premise & |                                 |
        Evidence  v                                 |
+------------------------------------+              |
|    Fact-Verification Agent (FVA)   |              |
|  - Cross-Encoder NLI Engine        |              |
|  - Entailment / Contradiction Test |              |
|  - Token Overlap & Cosine Metric   +--------------+
|  - Plain Language Explanation Gen  |
+-----------------+------------------+
                  |
                  | 5. All Claims Verified / Max Iterations Reached
                  v
+-------------------------------------------------------+
| FHIR Serialization & Telemetry Engine                 |
|  - Formats HL7 FHIR R4 Bundle (Patient/Condition/Obs) |
|  - Compiles Confidence, Sources, Latency Metrics      |
+-------------------------------------------------------+
```

### Agent Roles & Specifications

#### A. Clinical Transcription Agent (CTA)
- **Role**: Ingests raw, unstructured physician notes or transcripts. Synthesizes standardized SOAP clinical documentation (Chief Complaint, History of Present Illness, Physical Examination findings, Symptoms, Vital Signs, and Differential Diagnoses).
- **Core Mechanism**: Breaks down clinical conclusions into an array of *atomic, verifiable claims* (e.g., `"Sputum culture confirms Legionella pneumophila"` vs `"Patient exhibits bilateral lower lobe rales"`).
- **Model Recommendation**: Fast instruction-tuned clinical reasoning LLM (Google Gemini 1.5/2.5 Flash via official SDK, or local Ollama with `llama3.1:8b` / `mistral:7b`).

#### B. Medical Knowledge Retrieval Agent (MKRA)
- **Role**: Performs dual-modality retrieval across clinical knowledge bases for each atomic claim and diagnostic concept.
- **Knowledge Bases**:
  1. **WHO ICD-11 MMS Taxonomy**: Curated corpus of core ICD-11 codes, official WHO stem codes, category blocks, definitions, and inclusion/exclusion rules.
  2. **Biomedical Literature**: Open-access PubMed Central (PMC) abstracts and clinical consensus guidelines (IDSA, ATS, ADA, AHA).
  3. **Hierarchical Knowledge Graph**: In-memory NetworkX semantic graph linking Symptoms $\to$ Clinical Findings $\to$ Diseases $\to$ ICD-11 Stem Codes.
- **Retrieval Engine**: FAISS (`IndexFlatIP` with normalized vectors) indexed with biomedical sentence embeddings (e.g. `pritamdeka/BioBERT-mnli` or `sentence-transformers/all-MiniLM-L6-v2`). Retrieves top-k evidence snippets with exact inner product and cosine similarity scores.

#### C. Fact-Verification Agent (FVA)
- **Role**: Acts as an impartial auditor evaluating the groundedness of every clinical assertion.
- **Verification Engine**: Pretrained Natural Language Inference (NLI) Cross-Encoder (e.g., `cross-encoder/nli-deberta-v3-small`).
- **Inference Protocol**: Evaluates pair `(Premise: Retrieved Evidence Snippet, Hypothesis: Clinical Claim)`.
  - Produces calibrated probability distribution across `[Entailment, Neutral, Contradiction]`.
  - Computes word token overlap and Jaccard similarity.
  - Labels status: `supported` (High Entailment), `needs_review` (Neutral or Contradiction), or `corrected`.
  - Generates plain-language explanation of whether the claim is corroborated by clinical standards.

#### D. Orchestrator with Self-Correction Loop (RGVR)
- **Loop Logic**:
  1. For any claim where NLI yields `Neutral` or `Contradiction` (e.g., draft note asserts a specific pathogen when lab tests are merely pending):
  2. The orchestrator flags the defect (`"Hallucination / Unsupported Pathogen Assignment"`).
  3. Constructs a targeted re-retrieval query (e.g., `"WHO ICD-11 rule for pneumonia with unspecified organism CA01"`).
  4. Queries MKRA for updated grounding evidence.
  5. Prompts CTA with the feedback to regenerate a refined claim.
  6. Re-evaluates via FVA. Records each cycle as a `SelfCorrectionStep` (`iteration`, `unsupportedDraftClaim`, `detectedIssue`, `reRetrievalQuery`, `newEvidenceRetrieved`, `correctedClaim`, `confidenceGain`).
  7. Caps iterations at $N=2$ or $3$ to prevent infinite cycles.

---

## 2. Comprehensive Type Mapping (`src/types/clinical.ts`)

Every TypeScript field in `src/types/clinical.ts` is explicitly mapped to the backend service responsible for generating it:

| TypeScript Interface | Field Name | Producing Backend Agent / Service | Generation Strategy |
| :--- | :--- | :--- | :--- |
| **AgentStep** | `id`, `name`, `role`, `description`, `iconName` | Orchestrator (`pipeline.py`) | Standard step definitions in multi-agent pipeline. |
| | `status`, `progress`, `details`, `outputSummary` | Orchestrator (`pipeline.py`) | Dynamic progress state emitted during execution. |
| **ClaimVerification** | `id` | Orchestrator | Unique claim UUID (`cl-1`, `cl-2`). |
| | `claim` | Clinical Transcription Agent | Extracted atomic sentence hypothesis from clinical note. |
| | `retrievedEvidence` | Knowledge Retrieval Agent | Top-1 matching passage from FAISS biomedical index. |
| | `source` | Knowledge Retrieval Agent | Document metadata (e.g., `"ATS/IDSA Guidelines & PMC6814320"`). |
| | `sourceType` | Knowledge Retrieval Agent | Tagged corpus source (`'WHO ICD-11'`, `'PubMed Central'`). |
| | `relevanceScore` | Knowledge Retrieval Agent | Cosine similarity score normalized between 0.0 and 1.0. |
| | `nliResult` | Fact-Verification Agent | Argmax of NLI Cross-Encoder logits (`Entailment`, `Neutral`, `Contradiction`). |
| | `status` | Fact-Verification Agent | Derived from NLI verdict: `'supported'` if Entailment $\ge 0.70$, else `'needs_review'` / `'corrected'`. |
| | `plainExplanation` | Fact-Verification Agent | LLM explanation conditioned on claim, evidence, and NLI verdict. |
| | `technicalDetails.cosineSimilarity` | Knowledge Retrieval Agent | Vector dot product of normalized query and passage embeddings. |
| | `technicalDetails.tokenOverlap` | Fact-Verification Agent | Normalized Jaccard token overlap percentage (e.g., `"78.5%"`). |
| | `technicalDetails.model` | Fact-Verification Agent | Model identifier (e.g., `"cross-encoder/nli-deberta-v3-small"`). |
| | `technicalDetails.faissIndexScore` | Knowledge Retrieval Agent | Raw similarity metric from FAISS index query. |
| **SelfCorrectionStep** | `iteration` | Orchestrator | Loop index (1, 2, ...). |
| | `unsupportedDraftClaim` | CTA (initial draft) | Claim rejected during the verification step. |
| | `detectedIssue` | Fact-Verification Agent | Explanation of why claim failed entailment. |
| | `reRetrievalQuery` | Orchestrator / MKRA | Synthesized search query targeting the factual gap. |
| | `newEvidenceRetrieved` | Knowledge Retrieval Agent | New evidence passage retrieved using the refined query. |
| | `correctedClaim` | Clinical Transcription Agent | LLM-revised claim conditioned on critique and new evidence. |
| | `confidenceGain` | Orchestrator | Initial vs revised confidence delta (e.g., `"76% → 94%"`). |
| **ICD11CodingData** | `suggestedCode` | CTA + MKRA | Best matching stem code selected from ICD-11 candidates. |
| | `title`, `definition` | Knowledge Retrieval Agent | Official WHO ICD-11 MMS title and release definition. |
| | `confidence` | Orchestrator / FVA | Composite score derived from vector match + NLI entailment probability. |
| | `evidence` | Knowledge Retrieval Agent | Passages defining clinical inclusion/exclusion criteria. |
| | `status` | Fact-Verification Agent | `'Verified'` if supporting claims hold; else `'Needs Review'`. |
| | `hierarchy` (`chapter`, `block`, etc.)| Knowledge Retrieval Agent | Traversed parent nodes in the ICD-11 hierarchical tree. |
| | `alternativeCodes` | CTA + MKRA | Top 2–4 nearest neighbor codes from FAISS with differential rationales. |
| **ClinicalDocumentationData**| `patientSummary`, `clinicalFindings`, `symptoms`, `possibleInterpretation`, `vitalSigns`, `differentialDiagnosis` | Clinical Transcription Agent | Structured JSON extraction directly from unstructured physician note. |
| | `supportingEvidenceSummary` | Knowledge Retrieval Agent | List of cited guidelines and literature titles. |
| **KnowledgeGraphNode** | `id`, `label`, `type`, `definition`, `icdRelationship`, `evidence`, `x`, `y` | Knowledge Graph Service (`NetworkX`) | Entities extracted from note mapped to ontology graph; layout positions computed via Spring Layout or D3. |
| **KnowledgeGraphLink** | `source`, `target`, `relationship` | Knowledge Graph Service (`NetworkX`) | Semantic edges (`symptom_of`, `manifests_in`, `coded_as`, `treated_by`). |
| **fhirResource** | `resourceType: 'Bundle'`, entries (`Patient`, `Condition`, `Observation`) | FHIR Service | Standard HL7 FHIR R4 Bundle serialized from verified clinical data. |
| **metrics** | `confidence`, `sourcesCount`, `claimsVerified`, `claimsNeedingReview`, `latencyMs` | Orchestrator Telemetry | Quantitative execution metrics aggregated at pipeline completion. |

---

## 3. Pragmatic Research Project Scope vs. Production Overkill

To make this research system **real, reproducible, and executable locally without requiring datacenter clusters**:

| Dimension | Fictitious / Production Scale Claim | Realistic Research Implementation (Genuine & Working) | Rationale & Advantage |
| :--- | :--- | :--- | :--- |
| **Vector DB Scale** | "2.4M chunks" indexed | **Curated Corpus (~1,000–3,000 entries)**: Core WHO ICD-11 MMS Chapters (12 Respiratory, 05 Endocrine, 11 Circulatory) + 500+ full-text PubMed Central abstracts & clinical guidelines | Loads in <1 second into RAM; provides genuine sub-millisecond vector similarity; zero cloud hosting fees. |
| **Vector Index Engine** | Distributed enterprise FAISS cluster | **Python `faiss-cpu` (IndexFlatIP)** with `sentence-transformers` (`all-MiniLM-L6-v2` or `NeuML/pubmedbert-base-embeddings`) | Runs seamlessly on standard laptops/desktops without CUDA dependencies. Genuine mathematical dot-product similarity. |
| **NLI Verification Model** | Custom fine-tuned "Bio_ClinicalBERT-NLI-RAG" | **Off-the-shelf Pretrained Cross-Encoder**: `cross-encoder/nli-deberta-v3-small` or `cross-encoder/nli-distilroberta-base` | State-of-the-art zero-shot NLI performance on biomedical claims without overfitting; runs in ~25ms per claim pair. |
| **Knowledge Graph** | Enterprise Neo4j Aura / Bolt Cluster | **In-memory NetworkX graph** serialized to clean JSON nodes/edges matching frontend schema | Avoids Neo4j Java runtime, Docker daemon, and authentication overhead; easily supports graph traversal algorithms (shortest path, neighbor ego-graphs). |
| **Clinical LLM Engine** | Custom 70B parameter medical model | **Google Gemini 1.5 Flash** (via `google-genai` SDK) OR **Local Ollama** (`llama3.1:8b` / `mistral:7b`) | Extremely low latency, structured JSON mode support, generous free API limits, high clinical reasoning fidelity. |
| **Interoperability** | Complex EHR FHIR server integration | **Pydantic-based HL7 FHIR R4 document serializer** producing valid Patient, Condition, and Observation JSON bundles | Fully compliant with official HL7 FHIR R4 JSON schemas without requiring HAPI-FHIR server maintenance. |

---

## 4. Frontend Claims Audit & Recommended Alignment

The current frontend UI contains several aspirational or mocked claims. Here is the explicit breakdown of where they exist and how to address them:

| # | Current Frontend Location | Current Claim / Metric | Actual Reality | Recommended Action for Research System |
| :- | :--- | :--- | :--- | :--- |
| **1** | `src/data/techStack.ts` (L48) | *"Indexes 2.4M clinical chunks and WHO ICD-11 entity embeddings"* | Mocked static string; 2.4M chunks would require ~12GB RAM. | **Relabel honestly** to: *"Indexed Curated Corpus of 2,500+ WHO ICD-11 Entities & PubMed Clinical Abstracts via FAISS"*. |
| **2** | `src/data/techStack.ts` (L52-58) | *"Neo4j Graph Database: Traverses disease-symptom-causative organism paths"* | No Neo4j database exists; graph is mocked in `sampleCases.ts`. | **Implement via NetworkX** and relabel to: *"Medical Knowledge Graph (Ontological Subgraph & Hierarchy via NetworkX)"* (or run local Neo4j if preferred). |
| **3** | `src/data/techStack.ts` (L36-42), `WorkspaceFeaturesGrid.tsx` | *"Dense Passage Retrieval (DPR)"* | DPR is an older dual-encoder trained on Wikipedia. Modern medical RAG uses BioBERT or Sentence-Transformers. | **Update labeling** to: *"Dense Semantic Retrieval (FAISS + Biomedical Sentence Embeddings)"*. |
| **4** | `src/data/sampleCases.ts` (L88, 105...), `AnalyticsView.tsx` (L195) | Telemetry model: `"Bio_ClinicalBERT-NLI-RAG"` | No single public model exists by this exact combined name. | **Use genuine model telemetry**: Embedding: `all-MiniLM-L6-v2` / `PubMedBERT`; NLI: `cross-encoder/nli-deberta-v3-small`. |
| **5** | `src/types/clinical.ts` (L20), `EvidencePanel.tsx` (L39-40) | Source type: `'UpToDate Clinical'`, `'Cochrane Library'` | UpToDate is proprietary, copyrighted, and lacks a public API. | **Refocus corpus on open sources**: WHO ICD-11 MMS, PubMed Central (PMC), and Open Clinical Practice Guidelines (IDSA, ADA, AHA). |
| **6** | `src/data/techStack.ts` (L92), `AnalyticsView.tsx` (L60, 277, 288) | *"MIMIC-IV Benchmark: 148 Cohort Cases, 95.8% Top-1 match, 93.4% Confidence"* | Analytics view consists of hardcoded SVG visualizations. MIMIC-IV requires CITI certification & PhysioNet DUA. | **Clarify in UI & Paper**: Frame the 148-cohort data as the *"Reference Benchmark & Evaluation Baseline"*, while the live pipeline processes user-entered notes or benchmark vignettes. |
| **7** | `src/components/Header.tsx` (L56) | Multi-Agent Engine indicator | Static badge | Connect with a live health-check indicator `/api/health` that pings the FastAPI backend status. |

---

## 5. Scope Tradeoff Decision Points for the User

Before proceeding to code implementation, please review the following four scope tradeoff options:

1. **LLM Engine Choice**:
   - **Option A (Recommended)**: Google Gemini API (`gemini-1.5-flash` or `gemini-2.5-flash`). Fast, reliable structured JSON output, minimal setup.
   - **Option B**: Local Ollama (`llama3.1:8b` or `mistral:7b`). Fully offline, zero external API calls, but requires local GPU/RAM.
2. **Knowledge Graph Technology**:
   - **Option A (Recommended)**: In-memory **NetworkX** graph in Python that serializes directly into the frontend `KnowledgeGraphNode` and `KnowledgeGraphLink` format. Lightweight, zero infrastructure setup.
   - **Option B**: Local **Neo4j** instance (via Docker or desktop). Full Cypher graph query support, but adds container orchestration dependencies.
3. **Evidence Corpus Strategy**:
   - **Option A (Recommended)**: Bundled curated JSON/Parquet dataset (~1,500 entries) covering ICD-11 Chapter 12 (Respiratory), Chapter 05 (Endocrine), and Chapter 11 (Cardiovascular) plus matching PubMed clinical guidelines. Real FAISS index built on startup or pre-computed.
   - **Option B**: Dynamic live PubMed querying via NCBI Entrez E-utilities API + local ICD-11 index.
4. **UI Adaptation**:
   - **Option A (Recommended)**: Keep the existing frontend structure, wire the "Analyze Note" button to call the real FastAPI `/api/analyze` endpoint, add a live progress indicator for the multi-agent steps, and honestly align the tech stack labels.
   - **Option B**: Full UI revamp with real-time SSE (Server-Sent Events) streaming each agent's thoughts and self-correction iterations step-by-step.
