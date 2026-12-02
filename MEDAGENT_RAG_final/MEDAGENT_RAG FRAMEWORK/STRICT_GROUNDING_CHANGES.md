# Strict grounding changes

- Groq is supported as the LLM provider.
- Patient-specific documentation is source-fidelity filtered.
- Weak FAISS matches below 0.45 are not exposed as supporting evidence.
- NLI entailment must reach 0.70 and retrieval relevance must be >= 0.45.
- ICD-11 has no default diagnosis and requires patient-note support plus verified evidence.
- Explicit negative notes for asthma/pneumonia suppress coding.
- Confidence: High >=80, Moderate 50-79, Low <50.
- Unverified ICD-11 codes are not written into FHIR Condition resources.
- Human review is required for uncertain results.

Use synthetic/de-identified clinical notes for development.
