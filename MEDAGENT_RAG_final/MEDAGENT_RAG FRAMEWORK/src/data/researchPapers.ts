export interface ResearchPaper {
  id: string;
  title: string;
  authors: string;
  venueOrYear: string;
  category: 'Multi-Agent Coding' | 'Retrieval & RAG' | 'Medical Knowledge Graph' | 'Clinical Foundation' | 'Clinical Datasets';
  summary: string;
  relevanceToMedAgentRAG: string;
  linkText?: string;
}

export const RESEARCH_PAPERS: ResearchPaper[] = [
  {
    id: 'paper-1',
    title: 'Code Like Humans: A Multi-Agent Solution for Medical Coding',
    authors: 'Li et al.',
    venueOrYear: 'ACL / Medical Informatics 2024',
    category: 'Multi-Agent Coding',
    summary: 'Proposes decomposing clinical coding into role-specialized agents (transcriber, auditor, coding expert) mirroring human hospital clinical coding divisions.',
    relevanceToMedAgentRAG: 'Directly informs MedAgent multi-agent separation between Transcription, Retrieval, Coding, and Synthesis.'
  },
  {
    id: 'paper-2',
    title: 'Exploring LLM Multi-Agents for ICD Coding',
    authors: 'Wang, Zhang, et al.',
    venueOrYear: 'IEEE Transactions on Health Informatics 2024',
    category: 'Multi-Agent Coding',
    summary: 'Analyzes error modes in direct single-turn LLM medical coding and demonstrates marked F1 gains when agents cross-critique diagnostic candidate codes.',
    relevanceToMedAgentRAG: 'Provides empirical justification for verification and self-correction loops rather than raw one-shot generation.'
  },
  {
    id: 'paper-3',
    title: 'RAG-Coding: Retrieval-Augmented Generation for Automated Medical Coding',
    authors: 'Chen et al.',
    venueOrYear: 'EMNLP / BioNLP 2024',
    category: 'Retrieval & RAG',
    summary: 'Demonstrates that pairing dense retrieval of official coding index manuals and inclusion/exclusion criteria significantly reduces coding hallucinations.',
    relevanceToMedAgentRAG: 'Foundational framework for our Retrieval Agent querying WHO ICD-11 Foundation and MMS tabular files.'
  },
  {
    id: 'paper-4',
    title: 'Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection',
    authors: 'Asai, Min, Izacard et al.',
    venueOrYear: 'ICLR 2024',
    category: 'Retrieval & RAG',
    summary: 'Introduces reflection tokens to critique retrieved passages and generation factuality dynamically, initiating re-retrieval when claims lack groundedness.',
    relevanceToMedAgentRAG: 'Core algorithmic inspiration for our Self-Correction (RGVR) loop that re-prompts retrieval when NLI verification detects gaps.'
  },
  {
    id: 'paper-5',
    title: 'Medical Graph RAG: Towards Grounded Medical Reasoning with Knowledge Graphs',
    authors: 'Guo, Liu, et al.',
    venueOrYear: 'NeurIPS / Health Workshop 2024',
    category: 'Medical Knowledge Graph',
    summary: 'Combines vector retrieval with subgraph traversal across medical ontologies to prevent anatomically and clinically invalid inferences.',
    relevanceToMedAgentRAG: 'Powers our Knowledge Graph Agent connecting symptoms, diagnostic findings, and ICD-11 hierarchy nodes.'
  },
  {
    id: 'paper-6',
    title: 'Towards Expert-Level Medical Question Answering with Med-PaLM 2',
    authors: 'Singhal et al. (Google Research & DeepMind)',
    venueOrYear: 'Nature / arXiv 2023',
    category: 'Clinical Foundation',
    summary: 'Demonstrates clinician-level performance on medical benchmark questions using ensemble refinement, consensus voting, and factual alignment.',
    relevanceToMedAgentRAG: 'Benchmark for safe clinical communication, calibrated uncertainty, and clear distinction between decision support and autonomous diagnosis.'
  },
  {
    id: 'paper-7',
    title: 'From Local to Global: A Graph RAG Approach to Query-Focused Summarization',
    authors: 'Edge et al. (Microsoft Research)',
    venueOrYear: 'arXiv:2404.16130, 2024',
    category: 'Medical Knowledge Graph',
    summary: 'Utilizes hierarchical community clustering over extracted knowledge graphs to answer high-level synthesis questions with complete provenance.',
    relevanceToMedAgentRAG: 'Guides our hierarchical ICD-11 navigation (Chapter → Block → Category → Stem Code).'
  },
  {
    id: 'paper-8',
    title: 'MIMIC-IV: A Freely Accessible Electronic Health Record Dataset',
    authors: 'Johnson et al.',
    venueOrYear: 'PhysioNet / Scientific Data 2023',
    category: 'Clinical Datasets',
    summary: 'De-identified clinical database encompassing over 40,000 intensive care admissions with physician discharge summaries and verified billing codes.',
    relevanceToMedAgentRAG: 'Source of realistic de-identified clinical test patterns and baseline evaluation benchmarks.'
  },
  {
    id: 'paper-9',
    title: 'WHO ICD-11 Reference Guide and Foundation Component Architecture',
    authors: 'World Health Organization',
    venueOrYear: 'Geneva: WHO 2024',
    category: 'Clinical Foundation',
    summary: 'Official technical specification of ICD-11 MMS, ontological entities, inclusion/exclusion rules, and post-coordination coding conventions.',
    relevanceToMedAgentRAG: 'Definitive reference ground truth for all diagnostic codes, definitions, and hierarchical relationships.'
  }
];
