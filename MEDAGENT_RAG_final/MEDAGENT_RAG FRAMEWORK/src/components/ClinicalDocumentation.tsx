import React, { useState } from 'react';
import {
  FileText,
  Copy,
  Download,
  Search,
  Check,
  ShieldAlert,
  Stethoscope,
  Activity,
  HeartPulse,
  Share2
} from 'lucide-react';
import { ClinicalCase } from '../types/clinical';

interface ClinicalDocumentationProps {
  currentCase: ClinicalCase;
  onViewEvidence: () => void;
  onViewICD11: () => void;
}

export const ClinicalDocumentation: React.FC<ClinicalDocumentationProps> = ({
  currentCase,
  onViewEvidence,
  onViewICD11
}) => {
  const [copied, setCopied] = useState(false);
  const doc = currentCase.documentation;

  const handleCopy = () => {
    const text = `
MEDAGENT-RAG CLINICAL DOCUMENTATION SUMMARY
Case: ${currentCase.caseNumber}
Suggested ICD-11 Code: ${currentCase.icd11.suggestedCode} (${currentCase.icd11.title})
Confidence: ${currentCase.metrics.confidence}%

PATIENT SUMMARY:
${doc.patientSummary}

CLINICAL FINDINGS:
${doc.clinicalFindings.map((f) => `• ${f}`).join('\n')}

SYMPTOMS:
${doc.symptoms.map((s) => `• ${s}`).join('\n')}

POSSIBLE CLINICAL INTERPRETATION:
${doc.possibleInterpretation}

SUPPORTING EVIDENCE SUMMARY:
${doc.supportingEvidenceSummary.map((e) => `• ${e}`).join('\n')}

DISCLAIMER:
AI-generated content is intended for research and decision-support demonstration and should be reviewed by a qualified healthcare professional.
    `.trim();

    navigator.clipboard?.writeText(text);
    setCopied(true);
    setTimeout(() => setCopied(false), 2000);
  };

  const handleExportText = () => {
    const text = `MedAgent Clinical Documentation\nCase ${currentCase.caseNumber}\n${new Date().toISOString()}\n\n${JSON.stringify(doc, null, 2)}`;
    const blob = new Blob([text], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `Clinical_Doc_${currentCase.caseNumber}.txt`;
    link.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div id="clinical-documentation-section" className="bg-white rounded-2xl border border-slate-200/90 shadow-xs p-6 space-y-6">
      {/* Section Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2">
            <div className="p-1.5 rounded-lg bg-teal-50 text-teal-700">
              <FileText className="w-5 h-5" />
            </div>
            <h2 className="text-xl font-bold text-slate-900">Generated Clinical Documentation</h2>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Structured and factually audited clinical synthesis derived from input note with multi-agent consensus.
          </p>
        </div>

        {/* Action Controls */}
        <div className="flex flex-wrap items-center gap-2">
          <button
            id="copy-documentation-btn"
            onClick={handleCopy}
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-700 bg-slate-100 hover:bg-slate-200 px-3 py-1.5 rounded-lg transition-colors cursor-pointer"
          >
            {copied ? <Check className="w-3.5 h-3.5 text-emerald-600" /> : <Copy className="w-3.5 h-3.5 text-slate-500" />}
            <span>{copied ? 'Copied to Clipboard' : 'Copy Documentation'}</span>
          </button>

          <button
            id="export-documentation-btn"
            onClick={handleExportText}
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-700 bg-slate-100 hover:bg-slate-200 px-3 py-1.5 rounded-lg transition-colors cursor-pointer"
          >
            <Download className="w-3.5 h-3.5 text-slate-500" />
            <span>Export</span>
          </button>

          <button
            id="doc-view-evidence-btn"
            onClick={onViewEvidence}
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-teal-700 bg-teal-50 hover:bg-teal-100 border border-teal-200 px-3 py-1.5 rounded-lg transition-colors cursor-pointer"
          >
            <Search className="w-3.5 h-3.5 text-teal-600" />
            <span>View Evidence</span>
          </button>
        </div>
      </div>

      {/* Structured Sections */}
      <div className="space-y-5">
        {/* Patient Summary */}
        <div className="bg-slate-50/70 rounded-xl p-4 border border-slate-200/70">
          <h3 className="text-xs font-bold uppercase tracking-wider text-teal-700 mb-1.5 flex items-center gap-1.5">
            <Stethoscope className="w-4 h-4" />
            <span>Patient Summary</span>
          </h3>
          <p className="text-sm text-slate-800 leading-relaxed font-normal">
            {doc.patientSummary}
          </p>
        </div>

        {/* Vital Signs (if present) */}
        {doc.vitalSigns && (
          <div className="bg-white rounded-xl p-4 border border-slate-200/80">
            <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2.5 flex items-center gap-1.5">
              <Activity className="w-4 h-4 text-rose-500" />
              <span>Extracted Vital Signs & Clinical Indices</span>
            </h3>
            <div className="grid grid-cols-2 sm:grid-cols-5 gap-3">
              {Object.entries(doc.vitalSigns).map(([label, value]) => (
                <div key={label} className="bg-slate-50 p-2.5 rounded-lg border border-slate-100 text-center">
                  <span className="text-[11px] font-medium text-slate-500 block">{label}</span>
                  <span className="text-sm font-bold text-slate-900 mt-0.5 block">{value}</span>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Clinical Findings */}
        <div className="bg-white rounded-xl p-4 border border-slate-200/80">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2.5 flex items-center gap-1.5">
            <HeartPulse className="w-4 h-4 text-teal-600" />
            <span>Clinical Findings</span>
          </h3>
          <ul className="space-y-2">
            {doc.clinicalFindings.map((finding, idx) => (
              <li key={idx} className="text-sm text-slate-800 flex items-start gap-2.5">
                <span className="w-1.5 h-1.5 rounded-full bg-teal-600 mt-2 shrink-0" />
                <span className="leading-relaxed">{finding}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Symptoms */}
        <div className="bg-white rounded-xl p-4 border border-slate-200/80">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2.5 flex items-center gap-1.5">
            <Activity className="w-4 h-4 text-sky-600" />
            <span>Reported Symptoms</span>
          </h3>
          <ul className="space-y-2">
            {doc.symptoms.map((symptom, idx) => (
              <li key={idx} className="text-sm text-slate-800 flex items-start gap-2.5">
                <span className="w-1.5 h-1.5 rounded-full bg-sky-600 mt-2 shrink-0" />
                <span className="leading-relaxed">{symptom}</span>
              </li>
            ))}
          </ul>
        </div>

        {/* Possible Clinical Interpretation */}
        <div className="bg-teal-50/50 rounded-xl p-4 border border-teal-200/70">
          <div className="flex items-center justify-between gap-2 mb-1.5">
            <h3 className="text-xs font-bold uppercase tracking-wider text-teal-900 flex items-center gap-1.5">
              <span>Possible Clinical Interpretation</span>
              <span className="text-[10px] font-normal px-2 py-0.5 rounded-full bg-teal-100 text-teal-800">
                Evidence-Grounded Recommendation
              </span>
            </h3>
            <button
              onClick={onViewICD11}
              className="text-xs text-teal-700 hover:text-teal-900 font-semibold underline cursor-pointer"
            >
              Examine ICD-11 Code ({currentCase.icd11.suggestedCode})
            </button>
          </div>
          <p className="text-sm text-slate-800 leading-relaxed">
            {doc.possibleInterpretation}
          </p>
        </div>

        {/* Supporting Evidence Summary */}
        <div className="bg-slate-50/60 rounded-xl p-4 border border-slate-200/70">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2 flex items-center gap-1.5">
            <Search className="w-4 h-4 text-teal-600" />
            <span>Supporting Evidence Corpus</span>
          </h3>
          <div className="flex flex-wrap gap-2">
            {doc.supportingEvidenceSummary.map((ev, idx) => (
              <span
                key={idx}
                className="text-xs font-medium px-2.5 py-1 rounded-lg bg-white border border-slate-200 text-slate-700 shadow-2xs"
              >
                {ev}
              </span>
            ))}
          </div>
        </div>
      </div>

      {/* Safety / Medical Disclaimer */}
      <div className="p-3.5 rounded-xl bg-amber-50/70 border border-amber-200 text-amber-900 text-xs flex items-start gap-2.5">
        <ShieldAlert className="w-4 h-4 text-amber-600 shrink-0 mt-0.5" />
        <div>
          <span className="font-semibold text-amber-950">Clinical Disclaimer:</span>{' '}
          AI-generated content is intended for research and decision-support demonstration and should be reviewed by a qualified healthcare professional. Output does not constitute an autonomous medical diagnosis.
        </div>
      </div>
    </div>
  );
};
