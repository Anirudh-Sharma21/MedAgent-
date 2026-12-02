import { ClinicalCase } from '../types/clinical';

export function upsertCaseIntoHistory(cases: ClinicalCase[], incoming: ClinicalCase): ClinicalCase[] {
  if (!incoming?.id) {
    return cases;
  }

  const existingIndex = cases.findIndex((item) => item.id === incoming.id);

  if (existingIndex === -1) {
    return [incoming, ...cases];
  }

  const nextCases = [...cases];
  const [existingCase] = nextCases.splice(existingIndex, 1);

  return [
    {
      ...existingCase,
      ...incoming,
      documentation: incoming.documentation ?? existingCase.documentation,
      icd11: incoming.icd11 ?? existingCase.icd11,
      evidenceClaims: incoming.evidenceClaims ?? existingCase.evidenceClaims,
      selfCorrection: incoming.selfCorrection ?? existingCase.selfCorrection,
      knowledgeGraph: incoming.knowledgeGraph ?? existingCase.knowledgeGraph,
      fhirResource: incoming.fhirResource ?? existingCase.fhirResource,
      metrics: {
        ...existingCase.metrics,
        ...incoming.metrics,
      },
    },
    ...nextCases,
  ];
}
