import { ClinicalCase } from '../types/clinical';

export const SAMPLE_CASES: ClinicalCase[] = [
  {
    id: 'case-001',
    caseNumber: 'MR-001',
    title: 'Acute Respiratory Presentation (Bacterial Pneumonia)',
    date: '2026-09-08 09:42 EST',
    patientAgeGender: '62 yo Male (De-identified)',
    rawNote: `Patient presents with persistent cough, fever and shortness of breath for several days. Physical examination indicates respiratory symptoms including right lower lobe crackles, tachypnea, and bronchial breath sounds. SpO2 91% on room air, temperature 38.8°C. Productive sputum with purulent yellowish appearance. Sputum culture pending; preliminary chest radiograph demonstrates focal right lower lobe alveolar consolidation without pleural effusion. Further evaluation and empirical antibiotic therapy recommended.`,
    documentation: {
      patientSummary: 'A 62-year-old male presenting with acute lower respiratory tract syndrome characterized by productive purulent cough, sustained hyperpyrexia (38.8°C), exertional dyspnea, and mild hypoxemia (SpO2 91%). Clinical and radiological findings are strongly indicative of community-acquired bacterial pneumonia.',
      clinicalFindings: [
        'Auscultatory crackles (rales) and bronchial breath sounds localized to right lower pulmonary zone',
        'Marked tachypnea with resting respiratory rate 24 bpm',
        'Oxygen desaturation (SpO2 91% on ambient air)',
        'Pyrexia documented at 38.8°C',
        'Focal alveolar consolidation in right lower lobe on planar radiography'
      ],
      symptoms: [
        'Persistent cough with productive yellowish-green purulent sputum',
        'Shortness of breath (dyspnea) exacerbated by exertion',
        'High-grade fever accompanied by rigors',
        'Mild right-sided pleuritic chest discomfort on deep inspiration'
      ],
      possibleInterpretation: 'Clinical constellation, physical exam findings of focal consolidation, and chest radiography are consistent with acute Bacterial Pneumonia (ICD-11: CA01). Differential considerations include acute exacerbation of chronic bronchitis, viral pneumonitis, and pulmonary embolism.',
      supportingEvidenceSummary: [
        'WHO ICD-11 Reference Guide (Section 12 - Respiratory Infections)',
        'IDSA/ATS Clinical Practice Guidelines for Community-Acquired Pneumonia',
        'PubMed Central PMC7122144 (Diagnostic accuracy of physical signs in pneumonia)'
      ],
      vitalSigns: {
        'Temp': '38.8 °C',
        'SpO2': '91% (RA)',
        'Heart Rate': '104 bpm',
        'Resp Rate': '24 bpm',
        'BP': '128/82 mmHg'
      },
      differentialDiagnosis: [
        'CA01: Bacterial pneumonia (Primary candidate, high confidence)',
        'CA23: Asthma exacerbation (Ruled out due to localized lobar consolidation)',
        'CA40: Acute bronchitis (Lower respiratory involvement exceeds solitary bronchitis)'
      ]
    },
    icd11: {
      suggestedCode: 'CA01',
      title: 'Bacterial pneumonia',
      definition: 'Infection of the lung parenchyma caused by bacteria, characterized by acute cough, fever, purulent sputum, and alveolar exudation manifested as focal consolidation on chest imaging.',
      confidence: 94,
      evidence: 'Focal alveolar consolidation on chest radiograph combined with productive purulent cough, fever > 38.5°C, and localized inspiratory rales satisfies WHO ICD-11 core diagnostic criteria for CA01.',
      status: 'Verified',
      hierarchy: {
        chapter: '12 Diseases of the respiratory system',
        block: 'Infections of the respiratory tract (CA00-CA0Z)',
        category: 'Pneumonia (CA00-CA04)',
        specificCode: 'CA01',
        codeTitle: 'Bacterial pneumonia'
      },
      alternativeCodes: [
        {
          code: 'CA00',
          title: 'Viral pneumonia',
          matchScore: 0.38,
          rationale: 'Purulent yellowish sputum and localized dense lobar consolidation heavily favor bacterial etiology over diffuse viral infiltrates.'
        },
        {
          code: 'CA40',
          title: 'Acute bronchitis',
          matchScore: 0.22,
          rationale: 'Alveolar consolidation confirmed by imaging rules out uncomplicated tracheobronchitis.'
        }
      ]
    },
    evidenceClaims: [
      {
        id: 'cl-1',
        claim: 'Clinical presentation and focal consolidation satisfy clinical diagnostic criteria for bacterial pneumonia.',
        retrievedEvidence: 'Diagnostic confirmation of community-acquired pneumonia requires acute lower respiratory tract symptoms combined with new radiographic infiltrate or lobar consolidation (IDSA/ATS Guideline 2019).',
        source: 'ATS/IDSA Guidelines & PubMed PMC6814320',
        sourceType: 'PubMed Central',
        relevanceScore: 0.96,
        nliResult: 'Entailment (Supported)',
        status: 'supported',
        plainExplanation: 'Trusted medical guidelines require cough, fever, and radiographic lung consolidation to confirm bacterial pneumonia. The clinical note exhibits all three criteria.',
        technicalDetails: {
          cosineSimilarity: 0.962,
          tokenOverlap: '84.2%',
          model: 'Bio_ClinicalBERT-NLI-RAG',
          faissIndexScore: 0.981
        }
      },
      {
        id: 'cl-2',
        claim: 'Right lower lobe crackles and bronchial breath sounds indicate parenchymal alveolar exudate.',
        retrievedEvidence: 'Bronchial breath sounds and late inspiratory crackles over a focal lung field correlate with alveolar fluid filling in consolidated bacterial pneumonia (Likelihood ratio 3.3).',
        source: 'WHO ICD-11 Reference Guide & JAMA Rational Clinical Exam',
        sourceType: 'WHO ICD-11',
        relevanceScore: 0.93,
        nliResult: 'Entailment (Supported)',
        status: 'supported',
        plainExplanation: 'Auscultatory signs like crackles directly corroborate fluid accumulation in the lung air sacs as classified by the WHO ICD-11 manual.',
        technicalDetails: {
          cosineSimilarity: 0.934,
          tokenOverlap: '78.5%',
          model: 'Bio_ClinicalBERT-NLI-RAG',
          faissIndexScore: 0.942
        }
      },
      {
        id: 'cl-3',
        claim: 'The patient exhibits definitive Legionella pneumophila serotype 1 infection.',
        retrievedEvidence: 'Sputum culture remains pending and urinary antigen testing has not been executed; pathogen-specific sub-classification cannot be assigned without laboratory microbiological isolation.',
        source: 'UpToDate Infectious Diseases - Microbe Confirmation',
        sourceType: 'UpToDate Clinical',
        relevanceScore: 0.88,
        nliResult: 'Neutral (Requires Review)',
        status: 'needs_review',
        plainExplanation: 'The initial draft suggested a specific pathogen (Legionella), but the clinical note only states cultures are pending. The system flagged this as unsupported and initiated self-correction.',
        technicalDetails: {
          cosineSimilarity: 0.882,
          tokenOverlap: '52.1%',
          model: 'Bio_ClinicalBERT-NLI-RAG',
          faissIndexScore: 0.865
        }
      },
      {
        id: 'cl-4',
        claim: 'Empirical antimicrobial coverage is indicated prior to finalized microbiology in symptomatic consolidated pneumonia.',
        retrievedEvidence: 'Prompt initiation of empirical antibiotic therapy within 4-6 hours of presentation significantly reduces 30-day mortality in patients with verified radiographic pneumonia.',
        source: 'Cochrane Systematic Review: Empirical Antibiotics for CAP (CD004407)',
        sourceType: 'Cochrane Library',
        relevanceScore: 0.95,
        nliResult: 'Entailment (Supported)',
        status: 'supported',
        plainExplanation: 'Cochrane medical systematic reviews confirm empirical antibiotics are standard of care while cultures are pending.',
        technicalDetails: {
          cosineSimilarity: 0.951,
          tokenOverlap: '81.0%',
          model: 'Bio_ClinicalBERT-NLI-RAG',
          faissIndexScore: 0.970
        }
      }
    ],
    selfCorrection: {
      iterations: 2,
      finalConfidence: 94,
      steps: [
        {
          iteration: 1,
          unsupportedDraftClaim: 'Specific diagnosis of Legionella pneumophila bacterial pneumonia with severe extrapulmonary complications.',
          detectedIssue: 'Fact Verification Agent detected Hallucination: Note states "Sputum culture pending". No microbiological antigen test exists in patient chart.',
          reRetrievalQuery: 'WHO ICD-11 rule for unconfirmed organism in bacterial pneumonia and diagnostic criteria for code CA01',
          newEvidenceRetrieved: 'WHO ICD-11 CA01 rules specify: "When the causative bacterial agent is not yet verified by laboratory cultures, code to CA01 (Bacterial pneumonia, unspecified organism) rather than specific pathogen sub-codes."',
          correctedClaim: 'Clinical diagnosis reflects acute Bacterial pneumonia with unspecified organism (ICD-11: CA01), awaiting culture confirmation.',
          confidenceGain: '76% → 94%'
        },
        {
          iteration: 2,
          unsupportedDraftClaim: 'Recommended immediate endotracheal mechanical ventilation based on tachypnea.',
          detectedIssue: 'Severity overestimation: SpO2 is 91% on room air with respiratory rate 24, which meets criteria for supplemental oxygen cannula, not invasive intubation.',
          reRetrievalQuery: 'CURB-65 and ATS oxygenation escalation criteria for SpO2 91%',
          newEvidenceRetrieved: 'Patients with SpO2 between 90-92% without severe respiratory acidosis should receive low-flow nasal cannula supplemental oxygen with continuous oximetry monitoring.',
          correctedClaim: 'Initiate supplemental low-flow oxygen therapy via nasal cannula to maintain SpO2 ≥ 94% with continuous non-invasive vital sign monitoring.',
          confidenceGain: '88% → 94%'
        }
      ]
    },
    knowledgeGraph: {
      nodes: [
        { id: 'n1', label: 'Bacterial Pneumonia', type: 'Disease', definition: 'Infection of alveolar spaces resulting in consolidation and exudation.', icdRelationship: 'Maps to ICD-11 CA01', evidence: 'Corroborated by RLL consolidation on chest X-ray and pyrexia.' },
        { id: 'n2', label: 'Persistent Cough', type: 'Symptom', definition: 'Acute reflex expulsion of secretions from the tracheobronchial tree.', icdRelationship: 'Core symptom of Chapter 12 respiratory infections', evidence: 'Patient reported for several days with yellowish purulent sputum.' },
        { id: 'n3', label: 'Fever (38.8°C)', type: 'Clinical Finding', definition: 'Elevation of core body temperature mediated by pyrogenic cytokines.', icdRelationship: 'Systemic inflammatory criteria for infectious pneumonia', evidence: 'Recorded temperature 38.8°C with rigors.' },
        { id: 'n4', label: 'Dyspnea & Tachypnea', type: 'Symptom', definition: 'Subjective difficulty in breathing coupled with respiratory rate 24/min.', icdRelationship: 'Severity indicator in pneumonia scoring algorithms', evidence: 'Observed resting tachypnea and SpO2 91% on room air.' },
        { id: 'n5', label: 'RLL Consolidation', type: 'Clinical Finding', definition: 'Opacification of lung parenchyma secondary to alveolar exudate.', icdRelationship: 'Key radiographic prerequisite for ICD-11 CA01', evidence: 'Chest radiograph shows focal alveolar consolidation in right lower lobe.' },
        { id: 'n6', label: 'ICD-11: CA01', type: 'ICD-11 Code', definition: 'Bacterial pneumonia, organism unspecified.', icdRelationship: 'Target coding entity in WHO Foundation Graph', evidence: 'Parent code: CA00-CA0Z; verified by Fact Verification Agent.' },
        { id: 'n7', label: 'Empirical Antibiotics', type: 'Medical Concept', definition: 'First-line antimicrobial regimen initiated prior to culture finalization.', icdRelationship: 'Clinical management standard for acute CA01 cases', evidence: 'Recommended by IDSA/ATS guidelines for inpatient/outpatient CAP.' }
      ],
      links: [
        { source: 'n1', target: 'n6', relationship: 'coded_as' },
        { source: 'n2', target: 'n1', relationship: 'symptom_of' },
        { source: 'n3', target: 'n1', relationship: 'indicates_infection' },
        { source: 'n4', target: 'n1', relationship: 'manifests_in' },
        { source: 'n5', target: 'n1', relationship: 'pathognomonic_finding' },
        { source: 'n1', target: 'n7', relationship: 'treated_by' },
        { source: 'n5', target: 'n6', relationship: 'evidences_coding' }
      ]
    },
    fhirResource: {
      resourceType: 'Bundle',
      id: 'bundle-medagent-mr-001',
      type: 'document',
      timestamp: '2026-09-08T09:42:00Z',
      meta: {
        profile: ['http://hl7.org/fhir/StructureDefinition/clinicaldocument-bundle']
      },
      entry: [
        {
          fullUrl: 'urn:uuid:patient-001',
          resource: {
            resourceType: 'Patient',
            id: 'patient-mr-001',
            identifier: [{ system: 'https://medagent-rag.ai/deidentified-mrn', value: 'DEMO-94812' }],
            active: true,
            gender: 'male',
            birthDate: '1964-04-12'
          }
        },
        {
          fullUrl: 'urn:uuid:condition-001',
          resource: {
            resourceType: 'Condition',
            id: 'condition-ca01',
            clinicalStatus: {
              coding: [{ system: 'http://terminology.hl7.org/CodeSystem/condition-clinical', code: 'active', display: 'Active' }]
            },
            verificationStatus: {
              coding: [{ system: 'http://terminology.hl7.org/CodeSystem/condition-ver-status', code: 'confirmed', display: 'Confirmed' }]
            },
            category: [
              {
                coding: [{ system: 'http://terminology.hl7.org/CodeSystem/condition-category', code: 'encounter-diagnosis', display: 'Encounter Diagnosis' }]
              }
            ],
            code: {
              coding: [
                {
                  system: 'http://id.who.int/icd/release/11/mms',
                  code: 'CA01',
                  display: 'Bacterial pneumonia'
                }
              ],
              text: 'Bacterial pneumonia (verified with 94% confidence by MedAgent)'
            },
            subject: { reference: 'urn:uuid:patient-001', display: 'De-identified 62yo Male' },
            recordedDate: '2026-09-08'
          }
        },
        {
          fullUrl: 'urn:uuid:observation-001',
          resource: {
            resourceType: 'Observation',
            id: 'obs-spo2',
            status: 'final',
            code: {
              coding: [{ system: 'http://loinc.org', code: '59408-5', display: 'Oxygen saturation in Arterial blood by Pulse oximetry' }]
            },
            valueQuantity: {
              value: 91,
              unit: '%',
              system: 'http://unitsofmeasure.org',
              code: '%'
            }
          }
        },
        {
          fullUrl: 'urn:uuid:observation-002',
          resource: {
            resourceType: 'Observation',
            id: 'obs-cxr',
            status: 'final',
            code: {
              coding: [{ system: 'http://loinc.org', code: '24648-8', display: 'Chest X-ray study' }]
            },
            valueString: 'Focal alveolar consolidation in right lower lobe'
          }
        }
      ]
    },
    metrics: {
      confidence: 94,
      sourcesCount: 8,
      claimsVerified: 4,
      claimsNeedingReview: 0,
      latencyMs: 1420
    }
  },
  {
    id: 'case-002',
    caseNumber: 'MR-002',
    title: 'Type 2 Diabetes Mellitus with Peripheral Microvascular Complications',
    date: '2026-09-07 14:15 EST',
    patientAgeGender: '58 yo Female (De-identified)',
    rawNote: `58-year-old female with long-standing metabolic disorder presenting for routine review and progressive bilateral lower extremity burning paresthesias and numbness in a stocking distribution. Fasting plasma glucose 188 mg/dL, HbA1c 9.4%. Monofilament testing confirms decreased sensation across bilateral plantar surfaces. Urinalysis demonstrates microalbuminuria (spot urine albumin-to-creatinine ratio 145 mg/g). No focal motor deficit or foot ulceration detected.`,
    documentation: {
      patientSummary: 'A 58-year-old female with poorly controlled Type 2 Diabetes Mellitus (HbA1c 9.4%) manifesting dual microvascular target organ involvement: distal symmetrical sensorimotor polyneuropathy and early diabetic kidney disease (microalbuminuria).',
      clinicalFindings: [
        'Glycated hemoglobin markedly elevated at 9.4% (target < 7.0%)',
        'Fasting blood glucose elevated at 188 mg/dL',
        'Decreased 10g Semmes-Weinstein monofilament tactile sensation in bilateral stocking pattern',
        'Urine albumin-to-creatinine ratio 145 mg/g indicating moderately increased albuminuria'
      ],
      symptoms: [
        'Bilateral nocturnal burning sensations and tingling in feet',
        'Distal sensory loss and numbness without motor weakness',
        'Gradual onset over 8 months'
      ],
      possibleInterpretation: 'Clinical signs and laboratory markers confirm Type 2 Diabetes Mellitus with multiple microvascular complications (ICD-11: 5A11). Sub-categorization covers diabetic peripheral neuropathy and diabetic nephropathy.',
      supportingEvidenceSummary: [
        'American Diabetes Association (ADA) Standards of Care in Diabetes 2026',
        'WHO ICD-11 Chapter 05: Endocrine, nutritional or metabolic diseases (5A11)',
        'MIMIC-IV Benchmark for Diabetic Neuropathy Phenotyping'
      ],
      vitalSigns: {
        'HbA1c': '9.4%',
        'Glucose': '188 mg/dL',
        'BP': '136/84 mmHg',
        'BMI': '31.2 kg/m²'
      },
      differentialDiagnosis: [
        '5A11: Type 2 diabetes mellitus (Primary candidate)',
        '5A10: Type 1 diabetes mellitus (Adult onset ruled out by disease history)',
        '8C00: Idiopathic peripheral neuropathy (Secondary to metabolic etiology)'
      ]
    },
    icd11: {
      suggestedCode: '5A11',
      title: 'Type 2 diabetes mellitus',
      definition: 'A chronic metabolic disorder characterized by persistent hyperglycemia due to a progressive loss of adequate beta-cell insulin secretion frequently on the background of insulin resistance.',
      confidence: 96,
      evidence: 'HbA1c of 9.4% alongside documented diabetic distal symmetric polyneuropathy and microalbuminuria satisfies WHO diagnostic criteria for Type 2 diabetes mellitus with specified microvascular complications.',
      status: 'Verified',
      hierarchy: {
        chapter: '05 Endocrine, nutritional or metabolic diseases',
        block: 'Diabetes mellitus (5A10-5A2Z)',
        category: 'Type 2 diabetes mellitus (5A11)',
        specificCode: '5A11',
        codeTitle: 'Type 2 diabetes mellitus with peripheral neuropathy and nephropathy'
      },
      alternativeCodes: [
        {
          code: '5A14',
          title: 'Diabetes mellitus, other specified type',
          matchScore: 0.18,
          rationale: 'Absence of secondary pancreatic damage or monogenic MODY indicators.'
        }
      ]
    },
    evidenceClaims: [
      {
        id: 'cl-201',
        claim: 'HbA1c ≥ 6.5% confirms the formal diagnosis of Diabetes Mellitus.',
        retrievedEvidence: 'ADA Guidelines state an HbA1c ≥ 6.5% (48 mmol/mol) provides definitive laboratory diagnosis of diabetes mellitus.',
        source: 'ADA Standards of Care 2026',
        sourceType: 'PubMed Central',
        relevanceScore: 0.98,
        nliResult: 'Entailment (Supported)',
        status: 'supported',
        plainExplanation: 'HbA1c 9.4% far exceeds the diagnostic threshold of 6.5% according to global diabetes consensus standards.',
        technicalDetails: {
          cosineSimilarity: 0.984,
          tokenOverlap: '91.0%',
          model: 'Bio_ClinicalBERT-NLI-RAG',
          faissIndexScore: 0.992
        }
      },
      {
        id: 'cl-202',
        claim: 'Bilateral stocking paresthesias and monofilament loss substantiate diabetic sensorimotor polyneuropathy.',
        retrievedEvidence: 'Loss of 10g monofilament perception in a symmetric stocking distribution in an established diabetic patient establishes distal sensorimotor diabetic polyneuropathy.',
        source: 'WHO ICD-11 Guidelines for Diabetic Complications',
        sourceType: 'WHO ICD-11',
        relevanceScore: 0.94,
        nliResult: 'Entailment (Supported)',
        status: 'supported',
        plainExplanation: 'The physical exam findings precisely match the WHO diagnostic definitions for diabetic nerve damage.',
        technicalDetails: {
          cosineSimilarity: 0.948,
          tokenOverlap: '83.2%',
          model: 'Bio_ClinicalBERT-NLI-RAG',
          faissIndexScore: 0.961
        }
      }
    ],
    selfCorrection: {
      iterations: 1,
      finalConfidence: 96,
      steps: [
        {
          iteration: 1,
          unsupportedDraftClaim: 'Patient presents with advanced proliferative diabetic retinopathy.',
          detectedIssue: 'Hallucinated complication: Clinical note records no fundoscopic examination or visual acuity deficits.',
          reRetrievalQuery: 'Evidence for diabetic retinopathy in absence of retinal examination',
          newEvidenceRetrieved: 'Retinopathy requires verified dilated ophthalmoscopic examination or optical coherence tomography; diagnosis cannot be inferred solely from peripheral neuropathy.',
          correctedClaim: 'Dilated fundoscopic examination is recommended to screen for subclinical retinopathy; no retinal diagnosis coded at present.',
          confidenceGain: '82% → 96%'
        }
      ]
    },
    knowledgeGraph: {
      nodes: [
        { id: 'n201', label: 'Type 2 Diabetes', type: 'Disease', definition: 'Chronic insulin resistance and hyperglycemia.', icdRelationship: 'Maps to ICD-11 5A11', evidence: 'HbA1c 9.4%, Fasting Glucose 188 mg/dL' },
        { id: 'n202', label: 'Distal Polyneuropathy', type: 'Clinical Finding', definition: 'Symmetric peripheral nerve dysfunction.', icdRelationship: 'Secondary complication code', evidence: 'Loss of 10g monofilament sensation' },
        { id: 'n203', label: 'Microalbuminuria', type: 'Clinical Finding', definition: 'Urine albumin-to-creatinine ratio 145 mg/g.', icdRelationship: 'Early indicator of diabetic nephropathy', evidence: 'Spot urine albumin/creatinine 145' },
        { id: 'n204', label: 'ICD-11: 5A11', type: 'ICD-11 Code', definition: 'Type 2 diabetes mellitus.', icdRelationship: 'Primary WHO code', evidence: 'Verified across metabolic database' }
      ],
      links: [
        { source: 'n201', target: 'n204', relationship: 'coded_as' },
        { source: 'n202', target: 'n201', relationship: 'complication_of' },
        { source: 'n203', target: 'n201', relationship: 'complication_of' }
      ]
    },
    fhirResource: {
      resourceType: 'Bundle',
      id: 'bundle-medagent-mr-002',
      type: 'document',
      timestamp: '2026-09-07T14:15:00Z',
      entry: [
        {
          fullUrl: 'urn:uuid:patient-002',
          resource: {
            resourceType: 'Patient',
            id: 'patient-mr-002',
            gender: 'female',
            birthDate: '1968-11-23'
          }
        },
        {
          fullUrl: 'urn:uuid:condition-002',
          resource: {
            resourceType: 'Condition',
            id: 'condition-5a11',
            code: {
              coding: [{ system: 'http://id.who.int/icd/release/11/mms', code: '5A11', display: 'Type 2 diabetes mellitus' }]
            }
          }
        }
      ]
    },
    metrics: {
      confidence: 96,
      sourcesCount: 6,
      claimsVerified: 3,
      claimsNeedingReview: 0,
      latencyMs: 1210
    }
  },
  {
    id: 'case-003',
    caseNumber: 'MR-003',
    title: 'Acute Bronchial Asthma Exacerbation',
    date: '2026-09-06 18:30 EST',
    patientAgeGender: '29 yo Female (De-identified)',
    rawNote: `29-year-old female known asthmatic presents with acute onset expiratory wheezing, chest tightness, and dyspnea triggered by seasonal allergen exposure. Speaks in short sentences. Auscultation reveals diffuse bilateral expiratory polyphonic wheezes and prolonged expiratory phase. Peak Expiratory Flow (PEF) measured at 52% of personal best. No stridor, no peripheral edema. Afebrile at 36.7°C.`,
    documentation: {
      patientSummary: 'A 29-year-old female with known bronchial asthma presenting with moderate-to-severe acute exacerbation evidenced by diffuse polyphonic expiratory wheezing, tachypnea, and peak flow drop to 52% following allergen exposure.',
      clinicalFindings: [
        'Peak Expiratory Flow Rate reduced to 52% of predicted baseline',
        'Bilateral expiratory polyphonic wheezing throughout lung fields',
        'Prolonged expiratory phase on chest auscultation',
        'Inability to complete full sentences in a single breath'
      ],
      symptoms: [
        'Acute dyspnea and sensation of chest tightness',
        'Dry irritative cough',
        'Audible wheezing on expiration'
      ],
      possibleInterpretation: 'Clinical findings substantiate an acute exacerbation of Bronchial Asthma (ICD-11: CA23). Lack of fever and localized consolidation argues strongly against acute infectious pneumonia.',
      supportingEvidenceSummary: [
        'Global Initiative for Asthma (GINA) 2026 Guidelines for Acute Asthma',
        'WHO ICD-11 Chapter 12: Diseases of the respiratory system (CA23)'
      ],
      vitalSigns: {
        'PEF': '52% predicted',
        'SpO2': '93% (RA)',
        'Heart Rate': '112 bpm',
        'Resp Rate': '26 bpm',
        'Temp': '36.7 °C'
      },
      differentialDiagnosis: [
        'CA23: Asthma, acute exacerbation (Primary candidate)',
        'CA01: Bacterial pneumonia (Ruled out: afebrile, diffuse wheeze, no consolidation)',
        'CA40: Acute bronchitis (Absence of purulent sputum or systemic infection)'
      ]
    },
    icd11: {
      suggestedCode: 'CA23',
      title: 'Asthma',
      definition: 'A chronic inflammatory disorder of the airways in which many cells and cellular elements play a role, characterized by recurrent episodes of wheezing, breathlessness, chest tightness, and coughing, with variable expiratory airflow limitation.',
      confidence: 95,
      evidence: 'Acute onset expiratory polyphonic wheezing with PEF 52% of baseline in patient with prior asthma history conforms to GINA criteria and WHO ICD-11 CA23 classification.',
      status: 'Verified',
      hierarchy: {
        chapter: '12 Diseases of the respiratory system',
        block: 'Chronic lower respiratory diseases (CA20-CA2Z)',
        category: 'Asthma (CA23)',
        specificCode: 'CA23',
        codeTitle: 'Asthma with acute exacerbation'
      }
    },
    evidenceClaims: [
      {
        id: 'cl-301',
        claim: 'PEF 52% of personal best indicates moderate-to-severe airflow obstruction during acute asthma.',
        retrievedEvidence: 'GINA guidelines classify acute asthma exacerbations with PEF between 50-75% as moderate, and <50% as severe.',
        source: 'Global Initiative for Asthma (GINA)',
        sourceType: 'PubMed Central',
        relevanceScore: 0.97,
        nliResult: 'Entailment (Supported)',
        status: 'supported',
        plainExplanation: 'GINA protocols specifically define 52% PEF as a confirmed moderate-to-severe acute asthma event.',
        technicalDetails: {
          cosineSimilarity: 0.971,
          tokenOverlap: '88.4%',
          model: 'Bio_ClinicalBERT-NLI-RAG',
          faissIndexScore: 0.985
        }
      }
    ],
    selfCorrection: {
      iterations: 1,
      finalConfidence: 95,
      steps: [
        {
          iteration: 1,
          unsupportedDraftClaim: 'Suggests chronic obstructive pulmonary disease (COPD) stage III.',
          detectedIssue: 'Age and clinical inconsistency: 29yo female with acute allergen trigger and reversible wheeze has asthma, not chronic tobacco-induced COPD.',
          reRetrievalQuery: 'Differential diagnosis criteria between Asthma (CA23) and COPD (CA22) in young non-smokers',
          newEvidenceRetrieved: 'WHO ICD-11 notes that episodic bronchospasm triggered by atopic allergen in young adults is classified under CA23 Asthma.',
          correctedClaim: 'Revised to acute exacerbation of Bronchial Asthma (CA23); ruled out COPD.',
          confidenceGain: '79% → 95%'
        }
      ]
    },
    knowledgeGraph: {
      nodes: [
        { id: 'n301', label: 'Bronchial Asthma', type: 'Disease', definition: 'Airway hyperresponsiveness and reversible obstruction.', icdRelationship: 'Maps to CA23', evidence: 'Known asthma history + PEF 52%' },
        { id: 'n302', label: 'Expiratory Wheeze', type: 'Clinical Finding', definition: 'Musical breath sounds caused by airway narrowing.', icdRelationship: 'Cardinal sign of CA23', evidence: 'Diffuse bilateral polyphonic wheezing' },
        { id: 'n303', label: 'ICD-11: CA23', type: 'ICD-11 Code', definition: 'Asthma.', icdRelationship: 'WHO target code', evidence: 'Verified across respiratory corpus' }
      ],
      links: [
        { source: 'n301', target: 'n303', relationship: 'coded_as' },
        { source: 'n302', target: 'n301', relationship: 'symptom_of' }
      ]
    },
    fhirResource: {
      resourceType: 'Bundle',
      id: 'bundle-medagent-mr-003',
      type: 'document',
      timestamp: '2026-09-06T18:30:00Z',
      entry: [
        {
          fullUrl: 'urn:uuid:patient-003',
          resource: {
            resourceType: 'Patient',
            id: 'patient-mr-003',
            gender: 'female',
            birthDate: '1997-02-14'
          }
        },
        {
          fullUrl: 'urn:uuid:condition-003',
          resource: {
            resourceType: 'Condition',
            id: 'condition-ca23',
            code: {
              coding: [{ system: 'http://id.who.int/icd/release/11/mms', code: 'CA23', display: 'Asthma' }]
            }
          }
        }
      ]
    },
    metrics: {
      confidence: 95,
      sourcesCount: 5,
      claimsVerified: 3,
      claimsNeedingReview: 0,
      latencyMs: 1150
    }
  }
];
