import React from 'react';
import {
  History,
  CheckCircle2,
  AlertTriangle,
  ArrowRight,
  Search,
  Calendar,
  Tag,
  Stethoscope,
  Sparkles
} from 'lucide-react';
import { ClinicalCase } from '../types/clinical';

interface HistoryViewProps {
  cases: ClinicalCase[];
  currentCaseId: string;
  onSelectCase: (c: ClinicalCase) => void;
}

export const HistoryView: React.FC<HistoryViewProps> = ({
  cases,
  currentCaseId,
  onSelectCase
}) => {
  return (
    <div id="history-view-root" className="bg-white rounded-2xl border border-slate-200/90 shadow-xs p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2">
            <div className="p-1.5 rounded-lg bg-teal-50 text-teal-700">
              <History className="w-5 h-5" />
            </div>
            <h2 className="text-xl font-bold text-slate-900">Clinical Case History</h2>
            <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-slate-100 text-slate-700">
              {cases.length} Demo Encounters
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Browse and load pre-processed clinical cases to inspect their documentation, ICD-11 codings, and evidence provenance.
          </p>
        </div>
      </div>

      {/* Case Table / Card Grid */}
      <div className="space-y-3">
        {cases.map((c) => {
          const isSelected = c.id === currentCaseId;
          return (
            <div
              key={c.id}
              id={`history-case-card-${c.id}`}
              onClick={() => onSelectCase(c)}
              className={`p-4 rounded-xl border transition-all cursor-pointer flex flex-col sm:flex-row sm:items-center justify-between gap-4 ${
                isSelected
                  ? 'bg-teal-50/40 border-teal-300 ring-2 ring-teal-200/60 shadow-xs'
                  : 'bg-white border-slate-200 hover:border-slate-300 hover:bg-slate-50/60'
              }`}
            >
              <div className="flex items-start sm:items-center gap-3.5">
                <div
                  className={`w-10 h-10 rounded-xl flex items-center justify-center font-bold text-sm shrink-0 ${
                    isSelected ? 'bg-teal-600 text-white shadow-sm' : 'bg-slate-100 text-slate-700'
                  }`}
                >
                  <Stethoscope className="w-5 h-5" />
                </div>

                <div className="space-y-1">
                  <div className="flex items-center gap-2">
                    <span className="font-mono font-bold text-slate-900 text-sm">{c.caseNumber}</span>
                    <span className="text-slate-300">•</span>
                    <span className="font-semibold text-slate-800 text-sm">{c.title}</span>
                    {isSelected && (
                      <span className="text-[10px] font-bold px-2 py-0.5 rounded bg-teal-600 text-white">
                        Active In Workspace
                      </span>
                    )}
                  </div>

                  <div className="flex flex-wrap items-center gap-3 text-xs text-slate-500">
                    <span className="flex items-center gap-1 font-mono">
                      <Calendar className="w-3.5 h-3.5 text-slate-400" />
                      {c.date}
                    </span>
                    <span>Patient: {c.patientAgeGender}</span>
                    <span>Sources: {c.metrics.sourcesCount}</span>
                  </div>
                </div>
              </div>

              {/* Right KPI Badges & Action */}
              <div className="flex items-center justify-between sm:justify-end gap-4 shrink-0 pt-2 sm:pt-0 border-t sm:border-t-0 border-slate-100">
                <div className="text-left sm:text-right">
                  <div className="flex items-center gap-1.5 sm:justify-end">
                    <span className="font-mono font-bold text-teal-700 text-sm bg-teal-50 border border-teal-200 px-2 py-0.5 rounded">
                      {c.icd11.suggestedCode}
                    </span>
                    <span className="text-xs font-semibold text-slate-900">{c.icd11.title}</span>
                  </div>
                  <div className="text-[11px] text-slate-500 mt-0.5 flex items-center gap-1 sm:justify-end">
                    <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600" />
                    <span>Verified ({c.metrics.confidence}%)</span>
                  </div>
                </div>

                <button
                  className={`p-2 rounded-lg transition-colors cursor-pointer ${
                    isSelected
                      ? 'bg-teal-600 text-white'
                      : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                  }`}
                  aria-label="Open case"
                >
                  <ArrowRight className="w-4 h-4" />
                </button>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
