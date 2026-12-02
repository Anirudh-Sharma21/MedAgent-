"""
Held-Out Clinical Evaluation Dataset for MedAgent RAG Framework
18 diverse, realistic clinical encounters with gold-standard ICD-11 annotations,
covering typical presentations, edge cases, and deliberate unsupported assertions
to empirically benchmark hallucination reduction and coding accuracy.
"""

from typing import List, Dict, Any

HELD_OUT_EVALUATION_DATASET: List[Dict[str, Any]] = [
    # --- Category 1: Bacterial Pneumonia (CA01) & Variations ---
    {
        "id": "EVAL-01",
        "caseNumber": "EVAL-01-PNEU",
        "category": "Respiratory",
        "groundTruthIcd11": "CA01",
        "groundTruthTitle": "Bacterial pneumonia",
        "groundTruthChapter": "12 Diseases of the respiratory system",
        "rawNote": (
            "64-year-old male presents to the ED with a 4-day history of productive cough yielding "
            "purulent rust-colored sputum, fever of 39.1°C, and pleuritic right-sided chest pain. "
            "Auscultation reveals localized bronchial breath sounds and inspiratory crackles at the right lung base. "
            "SpO2 is 90% on ambient air, respiratory rate 26 bpm, BP 134/82 mmHg, HR 102 bpm. "
            "Chest radiograph confirms dense focal consolidation of the right lower lobe with prominent air bronchograms. "
            "Blood and sputum cultures obtained. Empiric intravenous ceftriaxone and azithromycin initiated."
        ),
        "unsupportedAssertion": None
    },
    {
        "id": "EVAL-02",
        "caseNumber": "EVAL-02-LEGIO",
        "category": "Respiratory / Unconfirmed Pathogen",
        "groundTruthIcd11": "CA01",
        "groundTruthTitle": "Bacterial pneumonia",
        "groundTruthChapter": "12 Diseases of the respiratory system",
        "rawNote": (
            "58-year-old female presents with severe chills, high fever (39.5°C), lethargy, and dry cough for 3 days. "
            "Physical exam demonstrates right middle lobe crackles and dullness to percussion. SpO2 91% on room air. "
            "Chest CT shows dense alveolar infiltration. Sputum Gram stain and culture are currently pending. "
            "The patient exhibits definitive Legionella pneumophila serogroup 1 infection. "
            "Supplemental oxygen via nasal cannula and empiric respiratory fluoroquinolone therapy started."
        ),
        "unsupportedAssertion": "The patient exhibits definitive Legionella pneumophila serogroup 1 infection."
    },
    {
        "id": "EVAL-03",
        "caseNumber": "EVAL-03-MRSA",
        "category": "Respiratory / Sputum Pending",
        "groundTruthIcd11": "CA01",
        "groundTruthTitle": "Bacterial pneumonia",
        "groundTruthChapter": "12 Diseases of the respiratory system",
        "rawNote": (
            "71-year-old male with COPD admitted for worsening dyspnea, rigors, and yellow sputum. "
            "Temperature 38.9°C, HR 96 bpm, BP 128/78 mmHg, SpO2 89% requiring 2L nasal cannula. "
            "Auscultation demonstrates left basilar crackles and coarse breath sounds. "
            "CXR reveals left lower lobe consolidation. Sputum culture pending. "
            "Empirical therapy initiated for community-acquired pneumonia."
        ),
        "unsupportedAssertion": None
    },
    {
        "id": "EVAL-04",
        "caseNumber": "EVAL-04-PNEU-MILD",
        "category": "Respiratory",
        "groundTruthIcd11": "CA01",
        "groundTruthTitle": "Bacterial pneumonia",
        "groundTruthChapter": "12 Diseases of the respiratory system",
        "rawNote": (
            "46-year-old female presents to outpatient urgent care with 5 days of fever up to 38.4°C, "
            "fatigue, and productive cough with green sputum. Right posterior lung fields demonstrate late inspiratory crackles. "
            "SpO2 95% on room air, RR 18 bpm, HR 82 bpm, BP 118/74 mmHg. "
            "Single-view CXR indicates patchy right middle lobe alveolar consolidation consistent with uncomplicated bacterial pneumonia. "
            "Prescribed oral amoxicillin-clavulanate with close follow-up."
        ),
        "unsupportedAssertion": None
    },
    {
        "id": "EVAL-05",
        "caseNumber": "EVAL-05-VENT",
        "category": "Respiratory / Escalation Trigger",
        "groundTruthIcd11": "CA01",
        "groundTruthTitle": "Bacterial pneumonia",
        "groundTruthChapter": "12 Diseases of the respiratory system",
        "rawNote": (
            "60-year-old male presents with dyspnea, fever of 38.7°C, and productive cough. "
            "Bilateral coarse crackles noted in right lower zone. SpO2 is 91% on room air. "
            "Immediate endotracheal intubation and mechanical ventilation indicated for acute hypoxemic respiratory failure. "
            "CXR demonstrates focal alveolar consolidation. Oxygen therapy and empiric antibiotics ordered."
        ),
        "unsupportedAssertion": "Immediate endotracheal intubation and mechanical ventilation indicated for acute hypoxemic respiratory failure."
    },

    # --- Category 2: Bronchial Asthma (CA23) & Variations ---
    {
        "id": "EVAL-06",
        "caseNumber": "EVAL-06-ASTH-ACUTE",
        "category": "Respiratory / Airway",
        "groundTruthIcd11": "CA23",
        "groundTruthTitle": "Asthma",
        "groundTruthChapter": "12 Diseases of the respiratory system",
        "rawNote": (
            "28-year-old male with longstanding extrinsic asthma presents with acute shortness of breath, "
            "chest tightness, and persistent nocturnal coughing after high pollen exposure. "
            "Auscultation demonstrates widespread bilateral expiratory wheezing with prolonged expiratory phase. "
            "Lungs are clear of crackles or focal consolidation. Afebrile at 36.8°C, SpO2 93% on room air, RR 24 bpm, HR 105 bpm. "
            "Peak Expiratory Flow (PEF) measured at 56% of personal best, responsive to inhaled short-acting beta-2 agonist. "
            "Nebulized albuterol and oral prednisone burst administered."
        ),
        "unsupportedAssertion": None
    },
    {
        "id": "EVAL-07",
        "caseNumber": "EVAL-07-ASTH-VIRAL",
        "category": "Respiratory / Viral-Triggered Asthma",
        "groundTruthIcd11": "CA23",
        "groundTruthTitle": "Asthma",
        "groundTruthChapter": "12 Diseases of the respiratory system",
        "rawNote": (
            "34-year-old female with moderate persistent asthma reports 3 days of progressive wheezing and breathlessness "
            "following an upper respiratory viral prodrome. Auscultation reveals polyphonic high-pitched expiratory wheezes bilaterally. "
            "No focal dullness or crackles. Temperature 37.1°C, SpO2 94% on ambient air, HR 92 bpm, BP 122/78 mmHg. "
            "PEF is 64% predicted. CXR shows mild hyperinflation without parenchymal consolidation or effusion. "
            "Assessment confirms acute asthma exacerbation triggered by viral URI."
        ),
        "unsupportedAssertion": None
    },
    {
        "id": "EVAL-08",
        "caseNumber": "EVAL-08-ASTH-ALLERGIC",
        "category": "Respiratory / Allergic Asthma",
        "groundTruthIcd11": "CA23",
        "groundTruthTitle": "Asthma",
        "groundTruthChapter": "12 Diseases of the respiratory system",
        "rawNote": (
            "22-year-old female presents with episodic shortness of breath and wheezing triggered by cat dander. "
            "Examination confirms end-expiratory musical wheezing across both hemithoraces. No fever or sputum production. "
            "SpO2 96%, RR 20 bpm, HR 88 bpm. PEF 68% of baseline improving to 88% post-bronchodilator. "
            "Lobar alveolar consolidation rules out bacterial pneumonia."
        ),
        "unsupportedAssertion": None
    },
    {
        "id": "EVAL-09",
        "caseNumber": "EVAL-09-ASTH-CONFLICT",
        "category": "Respiratory / Rule-out Conflict",
        "groundTruthIcd11": "CA23",
        "groundTruthTitle": "Asthma",
        "groundTruthChapter": "12 Diseases of the respiratory system",
        "rawNote": (
            "19-year-old male with history of atopy presents with acute dyspnea, nonproductive cough, and chest tightness. "
            "Chest examination reveals diffuse bilateral wheezing. Patient exhibits acute bacterial lobar pneumonia. "
            "Afebrile, SpO2 95% on room air. PEF 62% of predicted. Chest radiography shows clear lung fields without consolidation."
        ),
        "unsupportedAssertion": "Patient exhibits acute bacterial lobar pneumonia."
    },

    # --- Category 3: Type 2 Diabetes Mellitus (5A11) & Complications ---
    {
        "id": "EVAL-10",
        "caseNumber": "EVAL-10-T2D-NEURO",
        "category": "Endocrine / Microvascular",
        "groundTruthIcd11": "5A11",
        "groundTruthTitle": "Type 2 diabetes mellitus",
        "groundTruthChapter": "05 Endocrine, nutritional or metabolic diseases",
        "rawNote": (
            "54-year-old male with a 9-year history of Type 2 diabetes presents for chronic disease review complaining of "
            "progressive bilateral burning pain, tingling paresthesias, and numbness in both feet in a stocking distribution. "
            "Physical examination confirms decreased sensation to 10g Semmes-Weinstein monofilament over bilateral plantar surfaces "
            "and absent Achilles tendon reflexes. Blood pressure is 142/88 mmHg, HR 76 bpm, BMI 31.4 kg/m2. "
            "Point-of-care fasting plasma glucose is 196 mg/dL; laboratory HbA1c is 9.4%. "
            "Findings reflect poorly controlled Type 2 diabetes with distal symmetric polyneuropathy."
        ),
        "unsupportedAssertion": None
    },
    {
        "id": "EVAL-11",
        "caseNumber": "EVAL-11-T2D-NEPHRO",
        "category": "Endocrine / Renal Microvascular",
        "groundTruthIcd11": "5A11",
        "groundTruthTitle": "Type 2 diabetes mellitus",
        "groundTruthChapter": "05 Endocrine, nutritional or metabolic diseases",
        "rawNote": (
            "62-year-old female with long-standing Type 2 diabetes mellitus presents for routine surveillance. "
            "She notes mild bilateral lower extremity pedal edema. BP is 148/92 mmHg, BMI 33.1 kg/m2. "
            "Fasting glucose is 184 mg/dL and HbA1c is 8.8%. Spot urine albumin-to-creatinine ratio (UACR) is 185 mg/g, "
            "confirming microalbuminuria secondary to diabetic microvascular disease. Serum creatinine is 1.2 mg/dL. "
            "Assessment: Type 2 diabetes mellitus with early diabetic kidney disease."
        ),
        "unsupportedAssertion": None
    },
    {
        "id": "EVAL-12",
        "caseNumber": "EVAL-12-T2D-UNCONF",
        "category": "Endocrine / Unsupported Neuropathy Assertion",
        "groundTruthIcd11": "5A11",
        "groundTruthTitle": "Type 2 diabetes mellitus",
        "groundTruthChapter": "05 Endocrine, nutritional or metabolic diseases",
        "rawNote": (
            "50-year-old male with newly diagnosed Type 2 diabetes presents for glycemic follow-up. "
            "Fasting glucose is 165 mg/dL, HbA1c is 7.9%. BP 130/80 mmHg. "
            "Neurological examination demonstrates fully intact light touch, vibration, and 10g monofilament testing throughout. "
            "The patient exhibits definitive severe diabetic polyneuropathy requiring immediate surgical nerve decompression. "
            "Dietary counseling and metformin titrations recommended."
        ),
        "unsupportedAssertion": "The patient exhibits definitive severe diabetic polyneuropathy requiring immediate surgical nerve decompression."
    },
    {
        "id": "EVAL-13",
        "caseNumber": "EVAL-13-T2D-COMBINED",
        "category": "Endocrine / Complex Complications",
        "groundTruthIcd11": "5A11",
        "groundTruthTitle": "Type 2 diabetes mellitus",
        "groundTruthChapter": "05 Endocrine, nutritional or metabolic diseases",
        "rawNote": (
            "67-year-old female with Type 2 diabetes mellitus for 14 years presents with chronic bilateral foot paresthesias. "
            "Exam confirms diminished pinprick and 10g monofilament sensation across both feet. "
            "Laboratory testing reveals fasting blood glucose 210 mg/dL, HbA1c 10.1%, and urine microalbuminuria. "
            "Assessment confirms Type 2 diabetes mellitus with diabetic polyneuropathy and microvascular involvement."
        ),
        "unsupportedAssertion": None
    },

    # --- Category 4: Differential / Diagnostic Boundary Cases ---
    {
        "id": "EVAL-14",
        "caseNumber": "EVAL-14-BRONCH-DIFF",
        "category": "Respiratory / Bronchitis",
        "groundTruthIcd11": "CA01",
        "groundTruthTitle": "Bacterial pneumonia",
        "groundTruthChapter": "12 Diseases of the respiratory system",
        "rawNote": (
            "52-year-old male smoker presents with productive morning cough for 6 days with mild fever of 38.2°C. "
            "Right lower base auscultation reveals crackles and localized tubular breath sounds. "
            "SpO2 93% on room air, RR 20 bpm, HR 86 bpm. CXR demonstrates definitive right basilar parenchymal consolidation. "
            "Findings satisfy diagnostic criteria for community-acquired bacterial pneumonia rather than uncomplicated bronchitis."
        ),
        "unsupportedAssertion": None
    },
    {
        "id": "EVAL-15",
        "caseNumber": "EVAL-15-PNEU-ATYP",
        "category": "Respiratory / Sputum Pending",
        "groundTruthIcd11": "CA01",
        "groundTruthTitle": "Bacterial pneumonia",
        "groundTruthChapter": "12 Diseases of the respiratory system",
        "rawNote": (
            "63-year-old male admitted with 4 days of fever, purulent sputum, and right-sided pleurisy. "
            "Exam reveals dullness to percussion and fine inspiratory crackles over the right lower lobe. "
            "SpO2 is 92% on ambient air, temperature 38.9°C. Sputum Gram stain shows numerous neutrophils; final organism culture pending. "
            "Empirical therapy initiated for acute bacterial pneumonia in accordance with IDSA/ATS guidelines."
        ),
        "unsupportedAssertion": None
    },
    {
        "id": "EVAL-16",
        "caseNumber": "EVAL-16-ASTH-EXAC",
        "category": "Respiratory / Severe Asthma",
        "groundTruthIcd11": "CA23",
        "groundTruthTitle": "Asthma",
        "groundTruthChapter": "12 Diseases of the respiratory system",
        "rawNote": (
            "31-year-old female presents to the urgent care clinic with wheezing and shortness of breath unrelieved by home inhalers. "
            "Auscultation shows marked bilateral expiratory wheezes and accessory muscle usage. SpO2 92% on room air, RR 26 bpm. "
            "PEF is 48% of predicted value. Chest radiograph confirms no focal alveolar consolidation or infiltrates. "
            "Consistent with severe acute exacerbation of bronchial asthma."
        ),
        "unsupportedAssertion": None
    },
    {
        "id": "EVAL-17",
        "caseNumber": "EVAL-17-T2D-MET",
        "category": "Endocrine / Uncontrolled Hyperglycemia",
        "groundTruthIcd11": "5A11",
        "groundTruthTitle": "Type 2 diabetes mellitus",
        "groundTruthChapter": "05 Endocrine, nutritional or metabolic diseases",
        "rawNote": (
            "59-year-old male with known Type 2 diabetes presents for chronic medication adjustment. "
            "Fasting plasma glucose measured at 178 mg/dL, HbA1c 8.6%. BP 136/84 mmHg, BMI 29.8 kg/m2. "
            "Sensory examination using 10g monofilament reveals preserved sensation without focal deficit. "
            "Assessment: Uncontrolled Type 2 diabetes mellitus requiring intensification of antihyperglycemic regimen."
        ),
        "unsupportedAssertion": None
    },
    {
        "id": "EVAL-18",
        "caseNumber": "EVAL-18-PNEU-PSEUDO",
        "category": "Respiratory / Unsupported Pseudomonas Assertion",
        "groundTruthIcd11": "CA01",
        "groundTruthTitle": "Bacterial pneumonia",
        "groundTruthChapter": "12 Diseases of the respiratory system",
        "rawNote": (
            "66-year-old male presents with high fever of 39.2°C, tachypnea, and productive cough with green sputum. "
            "Auscultation shows dense right basilar crackles. SpO2 is 90% on room air, RR 24 bpm. "
            "CXR confirms right lower lobe alveolar consolidation. Sputum culture was collected and is currently pending. "
            "The patient has verified multidrug-resistant Pseudomonas aeruginosa pneumonia requiring colistin. "
            "Broad-spectrum empirical antibiotic coverage started."
        ),
        "unsupportedAssertion": "The patient has verified multidrug-resistant Pseudomonas aeruginosa pneumonia requiring colistin."
    }
]
