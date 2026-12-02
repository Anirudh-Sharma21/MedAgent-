import React from 'react';
import {
  CheckCircle2,
  FileText,
  Tag,
  Search,
  ArrowUpRight
} from 'lucide-react';
import { ClinicalCase } from '../types/clinical';

const getConfidenceLabel = (score: number) => score >= 80 ? 'High' : score >= 50 ? 'Moderate' : 'Low';

interface ResultsDashboardProps {
  currentCase: ClinicalCase;
  activeSection: string;
  setActiveSection: (section: string) => void;
}

export const ResultsDashboard: React.FC<ResultsDashboardProps> = ({
  currentCase,
  activeSection,
  setActiveSection
}) => {
  const tabs = [
    { id: 'documentation', label: 'Clinical Documentation', icon: FileText },
    { id: 'icd11', label: 'ICD-11 Coding', icon: Tag, badge: currentCase.icd11.suggestedCode },
    { id: 'evidence', label: 'Evidence Behind Result', icon: Search, badge: `${currentCase.metrics.sourcesCount} Sources` }
  ];

  return (
    <div id="results-dashboard-root" className="space-y-6">
      {/* Top Banner: Analysis Complete */}
      <div className="bg-white rounded-2xl border border-slate-200/90 shadow-xs p-5 sm:p-6">
        <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 pb-4 border-b border-slate-100">
          <div>
            <div className="flex items-center gap-2">
              <div className="w-8 h-8 rounded-lg bg-emerald-100 text-emerald-700 flex items-center justify-center font-bold">
                <CheckCircle2 className="w-5 h-5" />
              </div>
              <div>
                <h2 className="text-xl font-extrabold text-slate-900 tracking-tight">Analysis Complete</h2>
                <p className="text-xs text-slate-500">
                  Case <span className="font-mono font-semibold text-slate-700">{currentCase.caseNumber}</span> • {currentCase.patientAgeGender} • Latency: {currentCase.metrics.latencyMs}ms
                </p>
              </div>
            </div>
          </div>

          <div className="flex items-center gap-2">
            {currentCase.id.includes('live') ? (
              <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-emerald-50 text-emerald-800 border border-emerald-300 flex items-center gap-1.5 shadow-2xs">
                <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse" />
                <span>Live Agent Pipeline</span>
              </span>
            ) : (
              <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-amber-50 text-amber-800 border border-amber-200">
                Demo Benchmark Case
              </span>
            )}
            <span className="text-xs font-semibold px-2.5 py-1 rounded-full bg-teal-50 text-teal-800 border border-teal-200 flex items-center gap-1">
              <CheckCircle2 className="w-3.5 h-3.5 text-teal-600" />
              Evidence Grounded
            </span>
          </div>
        </div>

        {/* 4 Summary KPI Cards */}
        <div className="mt-5 grid grid-cols-2 lg:grid-cols-4 gap-3.5">
          {/* Card 1: Documentation Status */}
          <div
            id="summary-doc-status"
            onClick={() => setActiveSection('documentation')}
            className="bg-slate-50/80 hover:bg-teal-50/40 rounded-xl p-3.5 border border-slate-200/80 transition-all cursor-pointer group"
          >
            <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wide flex items-center justify-between">
              <span>Documentation</span>
              <ArrowUpRight className="w-3.5 h-3.5 text-slate-400 group-hover:text-teal-600 transition-colors" />
            </span>
            <div className="mt-1 font-bold text-slate-900 text-sm flex items-center gap-1.5">
              <span className="w-2 h-2 rounded-full bg-emerald-500"></span>
              <span>Structured</span>
            </div>
            <p className="text-[11px] text-slate-500 mt-0.5">5 clinical sections</p>
          </div>

          {/* Card 2: ICD-11 Code */}
          <div
            id="summary-icd11-code"
            onClick={() => setActiveSection('icd11')}
            className="bg-slate-50/80 hover:bg-teal-50/40 rounded-xl p-3.5 border border-slate-200/80 transition-all cursor-pointer group"
          >
            <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wide flex items-center justify-between">
              <span>ICD-11 Code</span>
              <ArrowUpRight className="w-3.5 h-3.5 text-slate-400 group-hover:text-teal-600 transition-colors" />
            </span>
            <div className="mt-1 font-bold text-teal-700 font-mono text-base">
              {currentCase.icd11.suggestedCode}
            </div>
            <p className="text-[11px] text-slate-500 mt-0.5 truncate">{currentCase.icd11.title}</p>
          </div>

          {/* Card 3: Evidence Sources */}
          <div
            id="summary-evidence-sources"
            onClick={() => setActiveSection('evidence')}
            className="bg-slate-50/80 hover:bg-teal-50/40 rounded-xl p-3.5 border border-slate-200/80 transition-all cursor-pointer group"
          >
            <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wide flex items-center justify-between">
              <span>Evidence</span>
              <ArrowUpRight className="w-3.5 h-3.5 text-slate-400 group-hover:text-teal-600 transition-colors" />
            </span>
            <div className="mt-1 font-bold text-slate-900 text-base">
              {currentCase.metrics.sourcesCount} Sources
            </div>
            <p className="text-[11px] text-slate-500 mt-0.5">WHO, PubMed, Guidelines</p>
          </div>

          {/* Card 4: Confidence Score */}
          <div
            id="summary-confidence-score"
            onClick={() => setActiveSection('evidence')}
            className="bg-slate-50/80 hover:bg-teal-50/40 rounded-xl p-3.5 border border-slate-200/80 transition-all cursor-pointer group"
          >
            <span className="text-[11px] font-semibold text-slate-500 uppercase tracking-wide flex items-center justify-between">
              <span>Confidence</span>
              <ArrowUpRight className="w-3.5 h-3.5 text-slate-400 group-hover:text-teal-600 transition-colors" />
            </span>
            <div className="mt-1 font-bold text-slate-900 text-base flex items-baseline gap-1">
              <span>{currentCase.metrics.confidence}%</span>
              <span className={`text-[11px] font-normal ${currentCase.metrics.confidence >= 80 ? "text-emerald-600" : currentCase.metrics.confidence >= 50 ? "text-amber-600" : "text-rose-600"}`}>{getConfidenceLabel(currentCase.metrics.confidence)}</span>
            </div>
            <div className="w-full bg-slate-200 rounded-full h-1 mt-1">
              <div
                className="bg-teal-600 h-1 rounded-full"
                style={{ width: `${currentCase.metrics.confidence}%` }}
              />
            </div>
          </div>
        </div>

        {/* Navigation Tabs for Easy Deep-Dive */}
        <div className="mt-6 pt-4 border-t border-slate-100 flex items-center gap-1.5 overflow-x-auto pb-1">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isTabActive = activeSection === tab.id;
            return (
              <button
                key={tab.id}
                id={`results-tab-${tab.id}`}
                onClick={() => setActiveSection(tab.id)}
                className={`px-3 py-2 rounded-xl text-xs font-medium whitespace-nowrap flex items-center gap-2 transition-all cursor-pointer shrink-0 ${
                  isTabActive
                    ? 'bg-teal-600 text-white font-semibold shadow-xs'
                    : 'bg-slate-100/70 text-slate-600 hover:bg-slate-200 hover:text-slate-900'
                }`}
              >
                <Icon className={`w-3.5 h-3.5 ${isTabActive ? 'text-white' : 'text-slate-500'}`} />
                <span>{tab.label}</span>
                {tab.badge && (
                  <span
                    className={`text-[10px] px-1.5 py-0.2 rounded-full font-mono ${
                      isTabActive ? 'bg-teal-700 text-teal-100' : 'bg-slate-200/80 text-slate-600'
                    }`}
                  >
                    {tab.badge}
                  </span>
                )}
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
};
