import React, { useState } from 'react';
import {
  Tag,
  CheckCircle2,
  Search,
  ExternalLink,
  ChevronRight,
  Info,
  Layers,
  FileCheck,
  AlertCircle
} from 'lucide-react';
import { ClinicalCase } from '../types/clinical';

interface ICD11CodingSectionProps {
  currentCase: ClinicalCase;
  onViewEvidence: () => void;
}

export const ICD11CodingSection: React.FC<ICD11CodingSectionProps> = ({
  currentCase,
  onViewEvidence
}) => {
  const icd = currentCase.icd11;
  const [detailsModalOpen, setDetailsModalOpen] = useState(false);
  const [reviewed, setReviewed] = useState(false);

  return (
    <div id="icd11-coding-section" className="bg-white rounded-2xl border border-slate-200/90 shadow-xs p-6 space-y-6">
      {/* Section Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2">
            <div className="p-1.5 rounded-lg bg-teal-50 text-teal-700">
              <Tag className="w-5 h-5" />
            </div>
            <h2 className="text-xl font-bold text-slate-900">ICD-11 Diagnostic Coding</h2>
            <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-teal-100 text-teal-800">
              WHO MMS Release
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Hierarchical categorization grounded in the World Health Organization International Classification of Diseases 11th Revision.
          </p>
        </div>

        {/* Top Actions */}
        <div className="flex flex-wrap items-center gap-2">
          <button
            id="icd-view-evidence-btn"
            onClick={onViewEvidence}
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-700 bg-slate-100 hover:bg-slate-200 px-3 py-1.5 rounded-lg transition-colors cursor-pointer"
          >
            <Search className="w-3.5 h-3.5 text-slate-500" />
            <span>View Supporting Evidence</span>
          </button>

          <button
            id="icd-details-btn"
            onClick={() => setDetailsModalOpen(true)}
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-teal-700 bg-teal-50 hover:bg-teal-100 border border-teal-200 px-3 py-1.5 rounded-lg transition-colors cursor-pointer"
          >
            <Info className="w-3.5 h-3.5 text-teal-600" />
            <span>View ICD-11 Details</span>
          </button>

          <button
            id="review-code-btn"
            onClick={() => setReviewed(!reviewed)}
            className={`inline-flex items-center gap-1.5 text-xs font-semibold px-3 py-1.5 rounded-lg transition-colors cursor-pointer ${
              reviewed
                ? 'bg-emerald-600 text-white shadow-xs'
                : 'bg-slate-900 hover:bg-slate-800 text-white'
            }`}
          >
            <FileCheck className="w-3.5 h-3.5" />
            <span>{reviewed ? 'Clinician Verified ✓' : 'Review Code'}</span>
          </button>
        </div>
      </div>

      {/* Main ICD-11 Structured Table / Summary Card */}
      <div className="overflow-hidden border border-slate-200 rounded-xl">
        <table className="w-full text-left text-sm">
          <tbody className="divide-y divide-slate-100">
            <tr className="bg-teal-50/40">
              <td className="py-3 px-4 font-semibold text-slate-700 w-1/4">Suggested Code</td>
              <td className="py-3 px-4">
                <div className="flex items-center gap-2">
                  <span className="font-mono font-extrabold text-teal-800 text-lg bg-teal-100/80 px-2.5 py-0.5 rounded border border-teal-300">
                    {icd.suggestedCode}
                  </span>
                  <span className="text-xs text-slate-500 font-mono">Stem Code (Linearization: MMS)</span>
                </div>
              </td>
            </tr>

            <tr>
              <td className="py-3 px-4 font-semibold text-slate-700">Code Title</td>
              <td className="py-3 px-4 font-bold text-slate-900 text-base">{icd.title}</td>
            </tr>

            <tr>
              <td className="py-3 px-4 font-semibold text-slate-700">Definition</td>
              <td className="py-3 px-4 text-slate-700 text-xs leading-relaxed">{icd.definition}</td>
            </tr>

            <tr>
              <td className="py-3 px-4 font-semibold text-slate-700">Confidence</td>
              <td className="py-3 px-4">
                <div className="flex items-center gap-3">
                  <span className="font-bold text-slate-900 text-sm">{icd.confidence}%</span>
                  <div className="w-40 bg-slate-200 rounded-full h-2">
                    <div
                      className="bg-teal-600 h-2 rounded-full"
                      style={{ width: `${icd.confidence}%` }}
                    />
                  </div>
                  <span className={`text-xs font-semibold ${icd.confidence >= 80 ? "text-emerald-600" : icd.confidence >= 50 ? "text-amber-600" : "text-rose-600"}`}>{icd.confidence >= 80 ? "High" : icd.confidence >= 50 ? "Moderate" : "Low"}</span>
                </div>
              </td>
            </tr>

            <tr>
              <td className="py-3 px-4 font-semibold text-slate-700">Evidence</td>
              <td className="py-3 px-4 text-slate-700 text-xs leading-relaxed">{icd.evidence}</td>
            </tr>

            {(icd.noteSupportScore !== undefined || icd.retrievalRelevanceScore !== undefined || icd.verificationScore !== undefined) && (
              <tr>
                <td className="py-3 px-4 font-semibold text-slate-700">Grounding Scores</td>
                <td className="py-3 px-4 text-xs text-slate-600">
                  <div className="flex flex-wrap gap-2">
                    {icd.noteSupportScore !== undefined && <span className="px-2 py-1 rounded bg-slate-100">Note support: {(icd.noteSupportScore * 100).toFixed(0)}%</span>}
                    {icd.retrievalRelevanceScore !== undefined && <span className="px-2 py-1 rounded bg-slate-100">Retrieval: {(icd.retrievalRelevanceScore * 100).toFixed(0)}%</span>}
                    {icd.verificationScore !== undefined && <span className="px-2 py-1 rounded bg-slate-100">Verification: {(icd.verificationScore * 100).toFixed(0)}%</span>}
                    {icd.codingConfidence !== undefined && <span className="px-2 py-1 rounded bg-teal-50 text-teal-800">Coding: {(icd.codingConfidence * 100).toFixed(0)}%</span>}
                  </div>
                </td>
              </tr>
            )}

            <tr>
              <td className="py-3 px-4 font-semibold text-slate-700">Status</td>
              <td className="py-3 px-4">
                <span className={`inline-flex items-center gap-1.5 text-xs font-semibold px-2.5 py-1 rounded-full border ${
                  icd.status === "Verified"
                    ? "bg-emerald-50 text-emerald-800 border-emerald-200"
                    : icd.status === "Provisional"
                      ? "bg-amber-50 text-amber-800 border-amber-200"
                      : "bg-slate-50 text-slate-700 border-slate-200"
                }`}>
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  <span>
                    {icd.status === "Verified"
                      ? "Verified against medical evidence"
                      : icd.status === "Provisional"
                        ? "Provisional — clinician review recommended"
                        : icd.status === "Terminology Not Found"
                          ? "Terminology not found — manual coding review required"
                          : "Needs human review"}
                  </span>
                </span>
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      {/* Visual Hierarchy: Chapter → Block → Category → Specific Code */}
      <div className="bg-slate-50/80 rounded-xl p-5 border border-slate-200">
        <div className="mb-3">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-700 flex items-center gap-1.5">
            <Layers className="w-4 h-4 text-teal-600" />
            <span>WHO ICD-11 Ontological Hierarchy</span>
          </h3>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-4 gap-2.5 text-center relative">
          {/* Chapter */}
          <div className="bg-white p-3 rounded-lg border border-slate-200 shadow-2xs">
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Chapter</span>
            <div className="font-semibold text-slate-900 text-xs mt-1 leading-snug">
              {icd.hierarchy.chapter}
            </div>
          </div>

          {/* Block */}
          <div className="bg-white p-3 rounded-lg border border-slate-200 shadow-2xs">
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Block</span>
            <div className="font-semibold text-slate-900 text-xs mt-1 leading-snug">
              {icd.hierarchy.block}
            </div>
          </div>

          {/* Category */}
          <div className="bg-white p-3 rounded-lg border border-slate-200 shadow-2xs">
            <span className="text-[10px] font-bold text-slate-400 uppercase tracking-wider">Category</span>
            <div className="font-semibold text-slate-900 text-xs mt-1 leading-snug">
              {icd.hierarchy.category}
            </div>
          </div>

          {/* Specific Code */}
          <div className="bg-teal-600 text-white p-3 rounded-lg shadow-sm border border-teal-700">
            <span className="text-[10px] font-bold text-teal-200 uppercase tracking-wider">Specific Code</span>
            <div className="font-extrabold text-white text-sm mt-1 leading-snug font-mono">
              {icd.hierarchy.specificCode}
            </div>
            <div className="text-[11px] text-teal-100 truncate mt-0.5">{icd.hierarchy.codeTitle}</div>
          </div>
        </div>
      </div>

      {/* Differential Alternative Candidate Codes (if any) */}
      {icd.alternativeCodes && icd.alternativeCodes.length > 0 && (
        <div className="bg-white rounded-xl p-4 border border-slate-200">
          <h3 className="text-xs font-bold uppercase tracking-wider text-slate-500 mb-2.5 flex items-center gap-1.5">
            <Info className="w-4 h-4 text-slate-400" />
            <span>Differential Candidate Codes Evaluated & Ruled Out</span>
          </h3>
          <div className="space-y-2.5">
            {icd.alternativeCodes.map((alt) => (
              <div
                key={alt.code}
                className="p-3 rounded-lg bg-slate-50 border border-slate-200/80 flex flex-col sm:flex-row sm:items-center justify-between gap-2 text-xs"
              >
                <div>
                  <div className="flex items-center gap-2">
                    <span className="font-mono font-bold text-slate-800 bg-slate-200/70 px-2 py-0.5 rounded">
                      {alt.code}
                    </span>
                    <span className="font-semibold text-slate-900">{alt.title}</span>
                  </div>
                  <p className="text-slate-500 mt-1">{alt.rationale}</p>
                </div>
                <div className="shrink-0 text-right">
                  <span className="text-[11px] text-slate-400 font-mono">Match Score: {alt.matchScore}</span>
                  <div className="text-[11px] font-semibold text-amber-700">Ruled out</div>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* ICD-11 Modal details if clicked */}
      {detailsModalOpen && (
        <div
          id="icd-modal-backdrop"
          onClick={() => setDetailsModalOpen(false)}
          className="fixed inset-0 bg-slate-900/40 backdrop-blur-xs z-50 flex items-center justify-center p-4"
        >
          <div
            id="icd-modal-content"
            onClick={(e) => e.stopPropagation()}
            className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-xl border border-slate-200 space-y-4"
          >
            <div className="flex items-center justify-between">
              <h3 className="font-bold text-slate-900 text-base">WHO ICD-11 Reference Guide Details</h3>
              <button
                onClick={() => setDetailsModalOpen(false)}
                className="text-slate-400 hover:text-slate-700 text-sm font-bold cursor-pointer"
              >
                ✕
              </button>
            </div>
            <div className="space-y-2 text-xs text-slate-700 leading-relaxed">
              <p>
                <strong className="text-slate-900">Entity URI:</strong>{' '}
                <span className="font-mono text-teal-700">http://id.who.int/icd/release/11/mms/{icd.suggestedCode}</span>
              </p>
              <p>
                <strong className="text-slate-900">Parent Concept:</strong> {icd.hierarchy.category}
              </p>
              <p>
                <strong className="text-slate-900">Chapter:</strong> {icd.hierarchy.chapter}
              </p>
              {icd.diagnosisQuery && (
                <p>
                  <strong className="text-slate-900">Diagnosis coded:</strong> {icd.diagnosisQuery}
                </p>
              )}
              <p>
                <strong className="text-slate-900">Code source:</strong> {icd.codeSource || 'Terminology lookup'}
              </p>
              <p>
                <strong className="text-slate-900">Coding basis:</strong> {icd.evidence}
              </p>
              <p className="text-slate-500">
                Always confirm the final code against the official WHO ICD-11 MMS browser (https://icd.who.int/browse) before use.
              </p>
            </div>
            <div className="pt-3 border-t border-slate-100 flex justify-end">
              <button
                onClick={() => setDetailsModalOpen(false)}
                className="bg-teal-600 hover:bg-teal-700 text-white text-xs font-semibold px-4 py-2 rounded-lg cursor-pointer"
              >
                Close Details
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
