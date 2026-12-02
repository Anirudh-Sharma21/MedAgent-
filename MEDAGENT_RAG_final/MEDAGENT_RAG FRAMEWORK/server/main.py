import logging
from fastapi import FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from server.config import settings
from server.models import (
    AnalyzeRequest,
    AnalyzeResponse,
    ClinicalDocumentationData,
    RetrieveRequest,
    RetrieveResponse,
    RetrievedEvidenceItem
)
from server.agents.transcription_agent import ClinicalTranscriptionAgent
from server.agents.retrieval_agent import MedicalKnowledgeRetrievalAgent
from server.agents.verification_agent import FactVerificationAgent
from server.orchestrator import SelfCorrectionOrchestrator

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s"
)
logger = logging.getLogger("medagent.server")

app = FastAPI(
    title="MedAgent RAG Server",
    description="Multi-Agent Self-Grounding Clinical Decision Support & ICD-11 Coding API",
    version="1.0.0"
)

# CORS middleware for frontend communication
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "*"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Instantiate agents & orchestrator
transcription_agent = ClinicalTranscriptionAgent()
retrieval_agent = MedicalKnowledgeRetrievalAgent()
verification_agent = FactVerificationAgent()
orchestrator = SelfCorrectionOrchestrator(
    transcription_agent=transcription_agent,
    retrieval_agent=retrieval_agent,
    verification_agent=verification_agent
)

@app.get("/api/health")
def health_check():
    """
    Health check endpoint returning active LLM provider and engine status
    """
    provider = transcription_agent._detect_provider()
    return {
        "status": "healthy",
        "service": "MedAgent RAG Server",
        "agents": [
            "Clinical Transcription Agent (CTA)",
            "Medical Knowledge Retrieval Agent (MKRA)",
            "Fact-Verification Agent (FVA)",
            "Self-Correction Orchestrator (RGVR)"
        ],
        "activeProvider": provider,
        "models": {
            "gemini": settings.GEMINI_MODEL,
            "groq": settings.GROQ_MODEL,
            "embedding": settings.EMBEDDING_MODEL,
            "nli": settings.NLI_MODEL,
        }
    }

@app.post("/api/analyze")
def analyze_note(request: AnalyzeRequest):
    """
    Full multi-agent pipeline: Transcription -> Retrieval -> Verification -> Self-Correction.
    """
    if not request.rawNote or not request.rawNote.strip():
        raise HTTPException(status_code=400, detail="rawNote cannot be empty")

    try:
        pipeline_output = orchestrator.process(request.rawNote, max_iterations=3)

        doc_data = pipeline_output["documentation"]
        evidence_claims = [c.model_dump() for c in pipeline_output["evidenceClaims"]]
        self_correction = pipeline_output["selfCorrection"].model_dump()
        icd11_data = pipeline_output["icd11"].model_dump() if hasattr(pipeline_output["icd11"], "model_dump") else pipeline_output["icd11"]
        kg_data = pipeline_output.get("knowledgeGraph", {"nodes": [], "links": []})
        fhir_resource = pipeline_output.get("fhirResource", {})

        result = {
            "status": "success",
            "provider": pipeline_output.get("provider", "default"),
            "id": pipeline_output.get("id", "case-live"),
            "caseNumber": pipeline_output.get("caseNumber", "MR-LIVE"),
            "title": pipeline_output.get("title", "Clinical Case"),
            "date": pipeline_output.get("date", ""),
            "rawNote": request.rawNote,
            "patientAgeGender": pipeline_output.get("patientAgeGender", "Adult Patient (De-identified)"),
            "documentation": doc_data.model_dump(),
            "icd11": icd11_data,
            "evidenceClaims": evidence_claims,
            "selfCorrection": self_correction,
            "knowledgeGraph": kg_data,
            "fhirResource": fhir_resource,
            "metrics": pipeline_output.get("metrics", {}),
            # Flattened fields directly matching ClinicalDocumentationData
            **doc_data.model_dump()
        }
        return JSONResponse(content=result)

    except ValueError as ve:
        logger.warning(f"Validation error in analyze_note: {ve}")
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.error(f"Error processing clinical note: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Transcription pipeline failed: {str(e)}")

@app.post("/api/retrieve", response_model=RetrieveResponse)
def retrieve_evidence(request: RetrieveRequest):
    """
    Given a clinical claim string, returns top-k matching biomedical evidence passages
    with FAISS inner product, cosine similarity scores, and token overlap telemetry
    matching ClaimVerification in src/types/clinical.ts.
    """
    if not request.claim or not request.claim.strip():
        raise HTTPException(status_code=400, detail="Claim string cannot be empty")

    top_k = request.topK or 5
    try:
        results = retrieval_agent.retrieve(request.claim, top_k=top_k)
        return RetrieveResponse(
            claim=request.claim,
            topK=len(results),
            results=results,
            model=retrieval_agent.model_name if not retrieval_agent._fallback_mode else "fallback-faiss",
            status="success"
        )
    except Exception as e:
        logger.error(f"Retrieval failed for claim: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Retrieval error: {str(e)}")

@app.get("/api/analytics")
def get_analytics():
    """
    Returns empirical evaluation results computed by eval_harness.py across
    the held-out clinical dataset (18 cases).
    """
    import json
    from pathlib import Path
    eval_json = Path(__file__).resolve().parent / "evaluation" / "eval_results.json"
    if not eval_json.exists():
        from server.evaluation.eval_harness import run_evaluation
        return run_evaluation()

    with open(eval_json, "r", encoding="utf-8") as f:
        return json.load(f)

@app.get("/api/analytics/csv")
def get_analytics_csv():
    """
    Streams the raw CSV evaluation report.
    """
    from pathlib import Path
    from fastapi.responses import FileResponse
    csv_path = Path(__file__).resolve().parent / "evaluation" / "eval_results.csv"
    if not csv_path.exists():
        from server.evaluation.eval_harness import run_evaluation
        run_evaluation()

    return FileResponse(
        path=str(csv_path),
        filename="medagent_evaluation_results.csv",
        media_type="text/csv"
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server.main:app", host=settings.HOST, port=settings.PORT, reload=True)
