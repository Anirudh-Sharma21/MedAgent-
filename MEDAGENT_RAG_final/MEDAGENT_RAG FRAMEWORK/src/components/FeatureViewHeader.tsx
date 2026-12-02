import React from 'react';
import {
  ArrowLeft,
  FileText,
  Tag,
  Search,
  History,
  BarChart3,
  LayoutGrid,
  Stethoscope
} from 'lucide-react';
import { ClinicalCase } from '../types/clinical';

interface FeatureViewHeaderProps {
  title: string;
  subtitle: string;
  activeView: string;
  onBackToGrid: () => void;
  onSelectView: (view: string) => void;
  currentCase: ClinicalCase;
  allCases: ClinicalCase[];
  onSelectCase: (c: ClinicalCase) => void;
}

export const FeatureViewHeader: React.FC<FeatureViewHeaderProps> = ({
  title,
  subtitle,
  activeView,
  onBackToGrid,
  onSelectView,
  currentCase,
  allCases,
  onSelectCase
}) => {
  const quickNavItems = [
    { id: 'documentation', label: 'Docs (SOAP)', icon: FileText },
    { id: 'icd11', label: 'ICD-11', icon: Tag },
    { id: 'evidence', label: 'Evidence RAG', icon: Search },
    { id: 'history', label: 'Case History', icon: History },
    { id: 'analytics', label: 'Analytics', icon: BarChart3 }
  ];

  return (
    <div id="feature-view-header" className="bg-white rounded-2xl border border-slate-200 shadow-xs p-4 sm:p-5 space-y-4">
      {/* Top row: Back button, Title, and Case Selector */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div className="flex items-center gap-3">
          <button
            id="back-to-features-grid-btn"
            onClick={onBackToGrid}
            className="flex items-center gap-2 px-3 py-2 rounded-xl bg-slate-100 hover:bg-slate-200/80 text-slate-800 text-xs font-semibold transition-all cursor-pointer shadow-2xs active:scale-95"
            title="Return to Features Grid"
          >
            <ArrowLeft className="w-4 h-4 text-slate-600" />
            <LayoutGrid className="w-4 h-4 text-teal-600" />
            <span>Features Grid</span>
          </button>

          <div className="h-6 w-px bg-slate-200 hidden sm:block" />

          <div>
            <h1 className="text-xl sm:text-2xl font-bold text-slate-900 tracking-tight flex items-center gap-2">
              <span>{title}</span>
            </h1>
            <p className="text-xs text-slate-500 mt-0.5">{subtitle}</p>
          </div>
        </div>

        {/* Active Patient Case Switcher */}
        <div className="flex items-center gap-2 bg-slate-50 border border-slate-200 rounded-xl p-1.5 self-start sm:self-auto">
          <div className="flex items-center gap-1.5 pl-2 text-xs font-semibold text-slate-600">
            <Stethoscope className="w-3.5 h-3.5 text-teal-600" />
            <span>Case:</span>
          </div>
          <select
            id="feature-header-case-selector"
            value={currentCase.id}
            onChange={(e) => {
              const found = allCases.find((c) => c.id === e.target.value);
              if (found) onSelectCase(found);
            }}
            className="text-xs font-semibold text-slate-800 bg-white border border-slate-200 rounded-lg px-2.5 py-1.5 focus:outline-none focus:ring-2 focus:ring-teal-500 cursor-pointer"
          >
            {allCases.map((c) => (
              <option key={c.id} value={c.id}>
                {c.caseNumber} - {c.title.slice(0, 24)}...
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Feature Quick-Switch Tabs */}
      <div className="flex items-center gap-1.5 overflow-x-auto pb-1 pt-1 border-t border-slate-100 scrollbar-none">
        <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400 mr-1 shrink-0">
          Features:
        </span>
        {quickNavItems.map((item) => {
          const Icon = item.icon;
          const isActive = activeView === item.id;
          return (
            <button
              key={item.id}
              onClick={() => onSelectView(item.id)}
              className={`flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-medium shrink-0 transition-all cursor-pointer ${
                isActive
                  ? 'bg-teal-600 text-white font-semibold shadow-xs'
                  : 'bg-slate-50 text-slate-600 hover:bg-slate-100 hover:text-slate-900 border border-slate-200/60'
              }`}
            >
              <Icon className="w-3.5 h-3.5" />
              <span>{item.label}</span>
            </button>
          );
        })}
      </div>
    </div>
  );
};
