from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field

class ClinicalDocumentationData(BaseModel):
    """
    Direct 1:1 mapping of ClinicalDocumentationData in src/types/clinical.ts
    """
    patientSummary: str = Field(
        ...,
        description="Comprehensive summary of patient demographics, presentation, and clinical trajectory."
    )
    clinicalFindings: List[str] = Field(
        default_factory=list,
        description="Objective physical exam, laboratory, and radiological findings."
    )
    symptoms: List[str] = Field(
        default_factory=list,
        description="Subjective patient-reported symptoms, onset, and complaints."
    )
    possibleInterpretation: str = Field(
        ...,
        description="Synthesis connecting clinical presentation to underlying pathophysiology and primary diagnostic impression."
    )
    supportingEvidenceSummary: List[str] = Field(
        default_factory=list,
        description="Key clinical criteria, guidelines, and reference standards supporting the diagnostic formulation."
    )
    vitalSigns: Optional[Dict[str, str]] = Field(
        default_factory=dict,
        description="Key-value mapping of documented vital signs (e.g., Temp, SpO2, Heart Rate, Resp Rate, BP)."
    )
    differentialDiagnosis: List[str] = Field(
        default_factory=list,
        description="Ranked candidate diagnoses with clinical justifications or rule-out criteria."
    )
    primaryDiagnosis: Optional[str] = Field(
        default=None,
        description="Single most specific primary diagnosis term (no hedging), used as the ICD-11 lookup query."
    )

class AnalyzeRequest(BaseModel):
    """
    Input payload for /api/analyze endpoint
    """
    rawNote: str = Field(
        ...,
        description="Unstructured clinical note, physician progress note, or consultation transcript."
    )

class ClaimTechnicalDetails(BaseModel):
    cosineSimilarity: float = Field(..., description="Cosine similarity score (0.0 to 1.0)")
    tokenOverlap: str = Field(..., description="Token overlap percentage (e.g. '78.5%')")
    model: str = Field(..., description="Embedding model name used for retrieval")
    faissIndexScore: float = Field(..., description="FAISS Inner Product metric")

class ClaimVerification(BaseModel):
    """
    Direct 1:1 mapping of ClaimVerification in src/types/clinical.ts
    """
    id: str
    claim: str
    retrievedEvidence: str
    source: str
    sourceType: str
    relevanceScore: float
    nliResult: str  # 'Entailment (Supported)' | 'Neutral (Requires Review)' | 'Contradiction (Refuted)'
    status: str     # 'supported' | 'needs_review' | 'corrected'
    plainExplanation: str
    technicalDetails: ClaimTechnicalDetails

class ICD11Hierarchy(BaseModel):
    chapter: str
    block: str
    category: str
    specificCode: str
    codeTitle: str

class AlternativeCodeData(BaseModel):
    code: str
    title: str
    matchScore: float
    rationale: str

class ICD11CodingData(BaseModel):
    suggestedCode: str
    title: str
    definition: str
    confidence: int
    evidence: str
    status: str  # Verified | Provisional | Needs Review | Terminology Not Found
    hierarchy: ICD11Hierarchy
    noteSupportScore: Optional[float] = None
    retrievalRelevanceScore: Optional[float] = None
    verificationScore: Optional[float] = None
    codingConfidence: Optional[float] = None
    alternativeCodes: Optional[List[AlternativeCodeData]] = Field(default_factory=list)
    codeSource: Optional[str] = None      # WHO ICD-11 API | NLM Clinical Tables | Local curated snapshot
    diagnosisQuery: Optional[str] = None  # the diagnosis text that was coded

class KnowledgeGraphNode(BaseModel):
    id: str
    label: str
    type: str
    definition: str
    icdRelationship: str
    evidence: str
    x: Optional[float] = None
    y: Optional[float] = None

class KnowledgeGraphLink(BaseModel):
    source: str
    target: str
    relationship: str

class SelfCorrectionStep(BaseModel):
    """
    Direct 1:1 mapping of SelfCorrectionStep in src/types/clinical.ts
    """
    iteration: int
    unsupportedDraftClaim: str
    detectedIssue: str
    reRetrievalQuery: str
    newEvidenceRetrieved: str
    correctedClaim: str
    confidenceGain: str

class SelfCorrectionData(BaseModel):
    iterations: int
    finalConfidence: int
    steps: List[SelfCorrectionStep] = Field(default_factory=list)

class AnalyzeResponse(BaseModel):
    """
    Complete ClinicalCase payload matching src/types/clinical.ts
    """
    id: str = "case-live"
    caseNumber: str = "MR-LIVE"
    title: str
    date: str
    rawNote: str
    patientAgeGender: str
    documentation: ClinicalDocumentationData
    icd11: ICD11CodingData
    evidenceClaims: List[ClaimVerification] = Field(default_factory=list)
    selfCorrection: SelfCorrectionData
    knowledgeGraph: Dict[str, Any]
    fhirResource: Dict[str, Any]
    metrics: Dict[str, Any]
    status: str = "success"
    provider: str = "default"

class RetrievedEvidenceItem(BaseModel):
    """
    Passage retrieved by MKRA matching ClaimVerification fields in src/types/clinical.ts
    """
    id: str = Field(..., description="Unique identifier for the evidence match")
    claim: str = Field(..., description="Input clinical claim string")
    retrievedEvidence: str = Field(..., description="Matching text passage from biomedical corpus")
    source: str = Field(..., description="Citation source name")
    sourceType: str = Field(..., description="Source classification: WHO ICD-11, PubMed Central, Cochrane Library, etc.")
    relevanceScore: float = Field(..., description="Relevance score (0.0 to 1.0)")
    technicalDetails: ClaimTechnicalDetails
    category: Optional[str] = None
    icdCode: Optional[str] = None

class RetrieveRequest(BaseModel):
    claim: str = Field(..., description="Clinical claim string to verify against knowledge corpus")
    topK: Optional[int] = Field(default=5, description="Number of top matching passages to retrieve")

class RetrieveResponse(BaseModel):
    claim: str
    topK: int
    results: List[RetrievedEvidenceItem]
    model: str
    status: str = "success"
