export interface TechItem {
  id: string;
  name: string;
  category: 'AI / Retrieval' | 'Knowledge & Graph' | 'Verification & Standards' | 'Clinical Datasets';
  shortDescription: string;
  roleInProject: string;
  badge: string;
}

export const TECH_ITEMS: TechItem[] = [
  {
    id: 'tech-llm',
    name: 'Large Language Models (LLM)',
    category: 'AI / Retrieval',
    shortDescription: 'Powers agent reasoning, clinical summarization, and draft ICD-11 extraction.',
    roleInProject: 'Acts as reasoning backbone for the multi-agent orchestration layer, transforming unstructured physician notes into candidate clinical structures.',
    badge: 'Core Engine'
  },
  {
    id: 'tech-rag',
    name: 'Retrieval-Augmented Generation (RAG)',
    category: 'AI / Retrieval',
    shortDescription: 'Grounds every clinical claim in peer-reviewed medical evidence before generation.',
    roleInProject: 'Queries clinical corpora to constrain hallucinations, providing verbatim medical reference passages for all diagnostic assertions.',
    badge: 'Grounding'
  },
  {
    id: 'tech-self-rag',
    name: 'Self-RAG / RGVR',
    category: 'AI / Retrieval',
    shortDescription: 'Adaptive self-reflection mechanism that critiques and re-retrieves when confidence drops.',
    roleInProject: 'Triggers the self-correction loop when claims fail NLI verification, initiating targeted re-querying until claims are factual.',
    badge: 'Self-Correction'
  },
  {
    id: 'tech-dpr',
    name: 'Dense Passage Retrieval (DPR)',
    category: 'AI / Retrieval',
    shortDescription: 'Dual-encoder dense semantic search for clinical sentence embeddings.',
    roleInProject: 'Maps clinical observations to medical guidelines using dense vector spaces beyond exact keyword overlap.',
    badge: 'Semantic Search'
  },
  {
    id: 'tech-faiss',
    name: 'FAISS (Facebook AI Similarity Search)',
    category: 'AI / Retrieval',
    shortDescription: 'Enables sub-millisecond similarity search over medical document embeddings.',
    roleInProject: 'Indexes 2.4M clinical chunks and WHO ICD-11 entity embeddings with inner-product index for real-time retrieval.',
    badge: 'Vector DB'
  },
  {
    id: 'tech-neo4j',
    name: 'Neo4j Graph Database',
    category: 'Knowledge & Graph',
    shortDescription: 'Stores and connects medical concepts and ICD-11 hierarchical relationships.',
    roleInProject: 'Traverses disease-symptom-causative organism and parent-child code paths to ensure diagnostic ontology integrity.',
    badge: 'Graph Store'
  },
  {
    id: 'tech-kg',
    name: 'Medical Knowledge Graph',
    category: 'Knowledge & Graph',
    shortDescription: 'Ontological graph linking symptoms, findings, and ICD-11 diagnostic entities.',
    roleInProject: 'Enforces medical coherence by verifying that extracted clinical findings map to valid ICD-11 nodes.',
    badge: 'Ontology'
  },
  {
    id: 'tech-nli',
    name: 'Natural Language Inference (NLI)',
    category: 'Verification & Standards',
    shortDescription: 'Evaluates premise-hypothesis entailment to certify whether evidence supports claims.',
    roleInProject: 'Fact Verification Agent calculates entailment probabilities, flagging unsupported claims as neutral or contradictory.',
    badge: 'Fact-Checking'
  },
  {
    id: 'tech-fhir',
    name: 'FHIR (HL7 Fast Healthcare Interoperability Resources)',
    category: 'Verification & Standards',
    shortDescription: 'Global standard for structuring and exchanging electronic health data.',
    roleInProject: 'Serializes verified clinical documentation and ICD-11 codes into FHIR Condition, Observation, and Patient bundles.',
    badge: 'Interoperability'
  },
  {
    id: 'tech-icd11',
    name: 'WHO ICD-11 Coding System',
    category: 'Verification & Standards',
    shortDescription: 'World Health Organization modern digital disease classification system.',
    roleInProject: 'Target diagnostic terminology, complete with Chapter, Block, Category, and Specific Stem Code hierarchies.',
    badge: 'Coding Standard'
  },
  {
    id: 'tech-mimic',
    name: 'MIMIC-IV Benchmark',
    category: 'Clinical Datasets',
    shortDescription: 'De-identified electronic health record benchmark database for critical care.',
    roleInProject: 'Provides validated de-identified discharge summaries for testing agent precision, recall, and coding consistency.',
    badge: 'Evaluation'
  }
];
