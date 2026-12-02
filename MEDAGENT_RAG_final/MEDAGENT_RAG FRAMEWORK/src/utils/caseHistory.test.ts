import test from 'node:test';
import assert from 'node:assert/strict';

import { upsertCaseIntoHistory } from './caseHistory';

const seed = [
  {
    id: 'a',
    caseNumber: 'MR-001',
    title: 'Alpha',
    date: '2026-01-01',
    rawNote: 'old note',
    patientAgeGender: 'Adult',
    documentation: { patientSummary: '', clinicalFindings: [], symptoms: [], possibleInterpretation: '', supportingEvidenceSummary: [], differentialDiagnosis: [] },
    icd11: { suggestedCode: 'A00', title: 'Alpha dx', definition: '', confidence: 80, evidence: '', status: 'Verified', hierarchy: { chapter: '', block: '', category: '', specificCode: 'A00', codeTitle: 'Alpha dx' } },
    evidenceClaims: [],
    selfCorrection: { iterations: 0, finalConfidence: 0, steps: [] },
    knowledgeGraph: { nodes: [], links: [] },
    fhirResource: {},
    metrics: { confidence: 80, sourcesCount: 0, claimsVerified: 0, claimsNeedingReview: 0, latencyMs: 0 },
  },
  {
    id: 'b',
    caseNumber: 'MR-002',
    title: 'Beta',
    date: '2026-01-02',
    rawNote: 'beta note',
    patientAgeGender: 'Adult',
    documentation: { patientSummary: '', clinicalFindings: [], symptoms: [], possibleInterpretation: '', supportingEvidenceSummary: [], differentialDiagnosis: [] },
    icd11: { suggestedCode: 'B00', title: 'Beta dx', definition: '', confidence: 82, evidence: '', status: 'Verified', hierarchy: { chapter: '', block: '', category: '', specificCode: 'B00', codeTitle: 'Beta dx' } },
    evidenceClaims: [],
    selfCorrection: { iterations: 0, finalConfidence: 0, steps: [] },
    knowledgeGraph: { nodes: [], links: [] },
    fhirResource: {},
    metrics: { confidence: 82, sourcesCount: 0, claimsVerified: 0, claimsNeedingReview: 0, latencyMs: 0 },
  },
] as any;

test('upsertCaseIntoHistory adds a new case to the front of the history list', () => {
  const result = upsertCaseIntoHistory(seed, {
    ...seed[0],
    id: 'c',
    caseNumber: 'MR-003',
    title: 'Gamma',
    rawNote: 'new dynamic analysis',
    metrics: { confidence: 91, sourcesCount: 2, claimsVerified: 2, claimsNeedingReview: 0, latencyMs: 500 },
  } as any);

  assert.equal(result[0].id, 'c');
  assert.equal(result.length, 3);
  assert.equal(result.map((caseItem) => caseItem.id).includes('a'), true);
});

test('upsertCaseIntoHistory updates an existing case instead of duplicating it', () => {
  const result = upsertCaseIntoHistory(seed, {
    ...seed[0],
    title: 'Alpha Updated',
    rawNote: 'updated note',
    metrics: { confidence: 97, sourcesCount: 3, claimsVerified: 3, claimsNeedingReview: 0, latencyMs: 200 },
  } as any);

  assert.equal(result.length, 2);
  assert.equal(result[0].title, 'Alpha Updated');
  assert.equal(result[0].rawNote, 'updated note');
});
