export type AgentStatus = 'pending' | 'processing' | 'verified' | 'needs_review' | 'completed';

export interface AgentStep {
  id: string;
  name: string;
  role: string;
  description: string;
  status: AgentStatus;
  progress: number;
  details?: string;
  outputSummary?: string;
  iconName: string;
}

export interface ClaimVerification {
  id: string;
  claim: string;
  retrievedEvidence: string;
  source: string;
  sourceType: 'WHO ICD-11' | 'PubMed Central' | 'Cochrane Library' | 'UpToDate Clinical' | 'MIMIC-IV Benchmarks';
  relevanceScore: number; // e.g. 0.94
  nliResult: 'Entailment (Supported)' | 'Neutral (Requires Review)' | 'Contradiction (Refuted)';
  status: 'supported' | 'needs_review' | 'corrected';
  plainExplanation: string;
  technicalDetails: {
    cosineSimilarity: number;
    tokenOverlap: string;
    model: string;
    faissIndexScore: number;
  };
}

export interface SelfCorrectionStep {
  iteration: number;
  unsupportedDraftClaim: string;
  detectedIssue: string;
  reRetrievalQuery: string;
  newEvidenceRetrieved: string;
  correctedClaim: string;
  confidenceGain: string;
}

export interface ICD11Hierarchy {
  chapter: string;
  block: string;
  category: string;
  specificCode: string;
  codeTitle: string;
}

export interface ICD11CodingData {
  suggestedCode: string;
  title: string;
  definition: string;
  confidence: number;
  evidence: string;
  status: 'Verified' | 'Provisional' | 'Needs Review' | 'Terminology Not Found';
  noteSupportScore?: number;
  retrievalRelevanceScore?: number;
  verificationScore?: number;
  codingConfidence?: number;
  codeSource?: string;
  diagnosisQuery?: string;
  hierarchy: ICD11Hierarchy;
  alternativeCodes?: Array<{
    code: string;
    title: string;
    matchScore: number;
    rationale: string;
  }>;
}

export interface ClinicalDocumentationData {
  primaryDiagnosis?: string | null;
  patientSummary: string;
  clinicalFindings: string[];
  symptoms: string[];
  possibleInterpretation: string;
  supportingEvidenceSummary: string[];
  vitalSigns?: Record<string, string>;
  differentialDiagnosis: string[];
}

export interface KnowledgeGraphNode {
  id: string;
  label: string;
  type: 'Disease' | 'Symptom' | 'Clinical Finding' | 'ICD-11 Code' | 'Related Condition' | 'Medical Concept';
  definition: string;
  icdRelationship: string;
  evidence: string;
  x?: number;
  y?: number;
}

export interface KnowledgeGraphLink {
  source: string;
  target: string;
  relationship: string;
}

export interface ClinicalCase {
  id: string;
  caseNumber: string;
  title: string;
  date: string;
  rawNote: string;
  patientAgeGender: string;
  documentation: ClinicalDocumentationData;
  icd11: ICD11CodingData;
  evidenceClaims: ClaimVerification[];
  selfCorrection: {
    iterations: number;
    finalConfidence: number;
    steps: SelfCorrectionStep[];
  };
  knowledgeGraph: {
    nodes: KnowledgeGraphNode[];
    links: KnowledgeGraphLink[];
  };
  fhirResource: Record<string, unknown>;
  metrics: {
    confidence: number;
    sourcesCount: number;
    claimsVerified: number;
    claimsNeedingReview: number;
    latencyMs: number;
  };
}
