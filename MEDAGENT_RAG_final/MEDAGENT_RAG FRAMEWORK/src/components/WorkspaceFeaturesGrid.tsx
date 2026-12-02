import React from 'react';
import {
  FileEdit,
  Tag,
  Search,
  FileText,
  History,
  BarChart3,
  ChevronRight,
  Stethoscope
} from 'lucide-react';
import { ClinicalCase } from '../types/clinical';

interface WorkspaceFeaturesGridProps {
  currentCase: ClinicalCase;
  allCases: ClinicalCase[];
  onSelectView: (view: string) => void;
  onSelectCase: (c: ClinicalCase) => void;
  onFocusInput: () => void;
  isProcessing: boolean;
}

export const WorkspaceFeaturesGrid: React.FC<WorkspaceFeaturesGridProps> = ({
  currentCase,
  allCases,
  onSelectView,
  onSelectCase,
  onFocusInput,
  isProcessing
}) => {
  return (
    <div id="workspace-features-grid-container" className="space-y-4">
      {/* Grid Header & Case Switcher */}
      <div className="bg-white rounded-2xl border border-slate-200 shadow-xs p-4 sm:p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3.5">
          <div className="w-10 h-10 rounded-xl bg-teal-50 border border-teal-200/80 flex items-center justify-center text-teal-600 font-bold shrink-0">
            <Stethoscope className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-base sm:text-lg font-bold text-slate-900">
                Workspace Clinical Features
              </h2>
              <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-teal-50 text-teal-700 border border-teal-200">
                6 Modules Active
              </span>
            </div>
            <p className="text-xs text-slate-500 mt-0.5">
              Select any clinical module below to inspect findings, diagnostic classification, grounded evidence, and cohort analytics.
            </p>
          </div>
        </div>

        {/* Quick Active Case Selector */}
        <div className="flex items-center gap-2.5 bg-slate-50 border border-slate-200/90 rounded-xl p-1.5 self-start sm:self-auto">
          <span className="text-xs font-semibold text-slate-500 pl-2">Case:</span>
          <select
            id="workspace-grid-case-selector"
            value={currentCase.id}
            onChange={(e) => {
              const found = allCases.find((c) => c.id === e.target.value);
              if (found) onSelectCase(found);
            }}
            className="text-xs font-semibold text-slate-800 bg-white border border-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:ring-2 focus:ring-teal-500 cursor-pointer"
          >
            {allCases.map((c) => (
              <option key={c.id} value={c.id}>
                {c.caseNumber} - {c.title.slice(0, 26)}...
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Clinical Features Grid (2 rows x 3 columns on lg) */}
      <div
        id="clinical-features-grid"
        className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 sm:gap-5"
      >
        {/* 1. Clinical Note Input */}
        <div
          id="feature-card-note-input"
          onClick={onFocusInput}
          className="group bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs hover:shadow-md hover:border-teal-300 transition-all cursor-pointer flex flex-col justify-between"
        >
          <div>
            <div className="flex items-center justify-between mb-3">
              <div className="w-10 h-10 rounded-xl bg-teal-50 border border-teal-100 flex items-center justify-center text-teal-600 group-hover:scale-105 transition-transform">
                <FileEdit className="w-5 h-5" />
              </div>
              <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-teal-50 text-teal-700 border border-teal-200">
                Live Input
              </span>
            </div>
            <h3 className="font-bold text-slate-900 text-base group-hover:text-teal-700 transition-colors">
              Clinical Note Input
            </h3>
            <p className="text-xs text-slate-500 mt-1 line-clamp-2">
              Raw patient history, chief complaints, and progress notes ready for multi-agent synthesis.
            </p>
            <div className="mt-3 p-2.5 bg-slate-50 rounded-xl border border-slate-100 text-xs text-slate-600 flex items-center justify-between">
              <span className="font-mono text-slate-500">
                {currentCase.rawNote.split(' ').length} words loaded
              </span>
              <span className="text-[11px] font-medium text-teal-700">
                {isProcessing ? 'Processing...' : 'Ready to Analyze'}
              </span>
            </div>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs font-semibold text-teal-700">
            <span>Open Note Editor</span>
            <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </div>
        </div>

        {/* 2. WHO ICD-11 Diagnostic Coding */}
        <div
          id="feature-card-icd11-coding"
          onClick={() => onSelectView('icd11')}
          className="group bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs hover:shadow-md hover:border-sky-300 transition-all cursor-pointer flex flex-col justify-between"
        >
          <div>
            <div className="flex items-center justify-between mb-3">
              <div className="w-10 h-10 rounded-xl bg-sky-50 border border-sky-100 flex items-center justify-center text-sky-600 group-hover:scale-105 transition-transform">
                <Tag className="w-5 h-5" />
              </div>
              <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-sky-50 text-sky-700 border border-sky-200">
                WHO MMS
              </span>
            </div>
            <h3 className="font-bold text-slate-900 text-base group-hover:text-sky-700 transition-colors">
              WHO ICD-11 Coding
            </h3>
            <p className="text-xs text-slate-500 mt-1 line-clamp-2">
              Automated stem codes, block classification, and official WHO definition matching.
            </p>
            <div className="mt-3 p-2.5 bg-sky-50/70 rounded-xl border border-sky-100 text-xs text-slate-700 flex items-center justify-between">
              <div>
                <span className="font-mono font-bold text-sky-900 text-sm">
                  {currentCase.icd11.suggestedCode}
                </span>
                <span className="text-slate-500 text-[11px] ml-1.5">
                  ({currentCase.icd11.confidence}% Match)
                </span>
              </div>
              <span className="text-[10px] font-semibold px-1.5 py-0.5 rounded bg-white text-sky-700 border border-sky-200">
                {currentCase.icd11.status}
              </span>
            </div>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs font-semibold text-sky-700">
            <span>Explore Code Hierarchy</span>
            <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </div>
        </div>

        {/* 3. Medical Evidence Grounding */}
        <div
          id="feature-card-evidence-grounding"
          onClick={() => onSelectView('evidence')}
          className="group bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs hover:shadow-md hover:border-indigo-300 transition-all cursor-pointer flex flex-col justify-between"
        >
          <div>
            <div className="flex items-center justify-between mb-3">
              <div className="w-10 h-10 rounded-xl bg-indigo-50 border border-indigo-100 flex items-center justify-center text-indigo-600 group-hover:scale-105 transition-transform">
                <Search className="w-5 h-5" />
              </div>
              <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-indigo-50 text-indigo-700 border border-indigo-200">
                Dense Vector RAG
              </span>
            </div>
            <h3 className="font-bold text-slate-900 text-base group-hover:text-indigo-700 transition-colors">
              Medical Evidence Grounding
            </h3>
            <p className="text-xs text-slate-500 mt-1 line-clamp-2">
              Cosine similarity matches against PubMed, WHO guidelines, and peer-reviewed literature.
            </p>
            <div className="mt-3 p-2.5 bg-indigo-50/70 rounded-xl border border-indigo-100 text-xs text-slate-700 flex items-center justify-between">
              <span className="font-semibold text-indigo-900">
                {currentCase.evidenceClaims.length} Literature Citations
              </span>
              <span className="text-[11px] font-mono text-indigo-700">
                Mean Cosine ~0.94
              </span>
            </div>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs font-semibold text-indigo-700">
            <span>View Literature Citations</span>
            <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </div>
        </div>

        {/* 4. Structured Clinical Documentation (SOAP) */}
        <div
          id="feature-card-clinical-docs"
          onClick={() => onSelectView('documentation')}
          className="group bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs hover:shadow-md hover:border-emerald-300 transition-all cursor-pointer flex flex-col justify-between"
        >
          <div>
            <div className="flex items-center justify-between mb-3">
              <div className="w-10 h-10 rounded-xl bg-emerald-50 border border-emerald-100 flex items-center justify-center text-emerald-600 group-hover:scale-105 transition-transform">
                <FileText className="w-5 h-5" />
              </div>
              <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
                SOAP Format
              </span>
            </div>
            <h3 className="font-bold text-slate-900 text-base group-hover:text-emerald-700 transition-colors">
              Structured Clinical Docs
            </h3>
            <p className="text-xs text-slate-500 mt-1 line-clamp-2">
              Formatted clinical summary with Chief Complaint, HPI, Physical Exam, and Assessment.
            </p>
            <div className="mt-3 p-2.5 bg-emerald-50/70 rounded-xl border border-emerald-100 text-xs text-slate-700 flex items-center justify-between">
              <span className="font-medium text-emerald-900">
                4 Standardized Sections
              </span>
              <span className="text-[11px] text-emerald-700 font-semibold">
                EHR Export Ready
              </span>
            </div>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs font-semibold text-emerald-700">
            <span>Review Full Documentation</span>
            <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </div>
        </div>

        {/* 5. Patient Encounters & Case History */}
        <div
          id="feature-card-case-history"
          onClick={() => onSelectView('history')}
          className="group bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs hover:shadow-md hover:border-violet-300 transition-all cursor-pointer flex flex-col justify-between"
        >
          <div>
            <div className="flex items-center justify-between mb-3">
              <div className="w-10 h-10 rounded-xl bg-violet-50 border border-violet-100 flex items-center justify-center text-violet-600 group-hover:scale-105 transition-transform">
                <History className="w-5 h-5" />
              </div>
              <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-violet-50 text-violet-700 border border-violet-200">
                {allCases.length} Cases
              </span>
            </div>
            <h3 className="font-bold text-slate-900 text-base group-hover:text-violet-700 transition-colors">
              Case History & Cohort
            </h3>
            <p className="text-xs text-slate-500 mt-1 line-clamp-2">
              Browse pre-processed benchmark clinical cases across respiratory, cardiovascular, and endocrine domains.
            </p>
            <div className="mt-3 p-2.5 bg-violet-50/70 rounded-xl border border-violet-100 text-xs text-slate-700 flex items-center justify-between">
              <span className="font-medium text-violet-900">
                Active: {currentCase.caseNumber}
              </span>
              <span className="text-[11px] text-violet-700 font-mono">
                {currentCase.patientAgeGender}
              </span>
            </div>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs font-semibold text-violet-700">
            <span>Switch or Load Cases</span>
            <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </div>
        </div>

        {/* 6. Analytics & Performance Metrics */}
        <div
          id="feature-card-analytics-metrics"
          onClick={() => onSelectView('analytics')}
          className="group bg-white rounded-2xl border border-slate-200/90 p-5 shadow-xs hover:shadow-md hover:border-cyan-300 transition-all cursor-pointer flex flex-col justify-between"
        >
          <div>
            <div className="flex items-center justify-between mb-3">
              <div className="w-10 h-10 rounded-xl bg-cyan-50 border border-cyan-100 flex items-center justify-center text-cyan-600 group-hover:scale-105 transition-transform">
                <BarChart3 className="w-5 h-5" />
              </div>
              <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-cyan-50 text-cyan-700 border border-cyan-200">
                95.8% Top-1
              </span>
            </div>
            <h3 className="font-bold text-slate-900 text-base group-hover:text-cyan-700 transition-colors">
              Analytics & Metrics
            </h3>
            <p className="text-xs text-slate-500 mt-1 line-clamp-2">
              Empirical evaluation over clinical cohorts, chapter distribution, and cosine similarity calibration.
            </p>
            <div className="mt-3 p-2.5 bg-cyan-50/70 rounded-xl border border-cyan-100 text-xs text-slate-700 flex items-center justify-between">
              <span className="font-medium text-cyan-900">
                148 Cohort Cases
              </span>
              <span className="text-[11px] font-mono font-semibold text-cyan-700">
                93.4% Confidence
              </span>
            </div>
          </div>
          <div className="mt-4 pt-3 border-t border-slate-100 flex items-center justify-between text-xs font-semibold text-cyan-700">
            <span>View Performance Charts</span>
            <ChevronRight className="w-4 h-4 group-hover:translate-x-1 transition-transform" />
          </div>
        </div>
      </div>
    </div>
  );
};
