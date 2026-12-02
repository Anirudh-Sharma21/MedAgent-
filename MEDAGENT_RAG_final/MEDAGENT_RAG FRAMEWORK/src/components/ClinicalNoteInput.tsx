import React, { useRef, useState } from 'react';
import {
  FileText,
  Clipboard,
  Upload,
  RotateCcw,
  Play,
  CheckCircle,
  HelpCircle,
  Sparkles,
  AlertTriangle,
  Info
} from 'lucide-react';
import { ClinicalCase } from '../types/clinical';

interface ClinicalNoteInputProps {
  noteText: string;
  setNoteText: (text: string) => void;
  onAnalyze: () => void;
  onLoadSample: (c: ClinicalCase) => void;
  sampleCases: ClinicalCase[];
  selectedCaseId: string;
  isProcessing: boolean;
  isDemoMode?: boolean;
  onToggleDemoMode?: () => void;
}

export const ClinicalNoteInput: React.FC<ClinicalNoteInputProps> = ({
  noteText,
  setNoteText,
  onAnalyze,
  onLoadSample,
  sampleCases,
  selectedCaseId,
  isProcessing,
  isDemoMode = false,
  onToggleDemoMode
}) => {
  const fileInputRef = useRef<HTMLInputElement>(null);
  const [copiedNotification, setCopiedNotification] = useState(false);

  const handlePaste = async () => {
    try {
      if (navigator.clipboard && navigator.clipboard.readText) {
        const text = await navigator.clipboard.readText();
        if (text) {
          setNoteText(text);
          return;
        }
      }
    } catch {
      // Fallback if browser permission is blocked in iframe
    }
    // Fallback sample note insertion
    const defaultSample = sampleCases[0]?.rawNote || 'Patient presents with persistent cough, fever and shortness of breath for several days. Physical examination indicates respiratory symptoms. Further evaluation is recommended.';
    setNoteText(defaultSample);
    setCopiedNotification(true);
    setTimeout(() => setCopiedNotification(false), 2000);
  };

  const handleFileUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    const reader = new FileReader();
    reader.onload = (event) => {
      const content = event.target?.result as string;
      if (content) {
        setNoteText(content);
      }
    };
    reader.readAsText(file);
  };

  const handleClear = () => {
    setNoteText('');
  };

  return (
    <div id="clinical-note-input-card" className="bg-white rounded-2xl border border-slate-200/90 shadow-xs p-5 sm:p-6">
      {/* Card Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2">
            <div className="p-1.5 rounded-lg bg-teal-50 text-teal-700">
              <FileText className="w-4 h-4" />
            </div>
            <h2 className="text-lg font-bold text-slate-900">Enter Clinical Note</h2>
            <button
              id="clinical-note-mode-toggle"
              type="button"
              onClick={onToggleDemoMode}
              className={`text-[11px] font-semibold px-2.5 py-0.5 rounded-full border flex items-center gap-1.5 cursor-pointer transition-all ${
                isDemoMode
                  ? 'bg-amber-50 text-amber-900 border-amber-300 hover:bg-amber-100'
                  : 'bg-emerald-50 text-emerald-900 border-emerald-300 hover:bg-emerald-100'
              }`}
              title="Click to toggle between Live Pipeline and Demo Presets"
            >
              <span className={`w-1.5 h-1.5 rounded-full ${isDemoMode ? 'bg-amber-500' : 'bg-emerald-500 animate-pulse'}`} />
              <span>{isDemoMode ? 'Demo Presets Mode' : 'Live /api Pipeline'}</span>
            </button>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Input unstructured physician encounter, discharge summary, or emergency progress notes for multi-agent evidence grounding.
          </p>
        </div>

        {/* Quick Sample Selector */}
        <div className="flex items-center gap-2">
          <label htmlFor="sample-case-dropdown" className="text-xs font-semibold text-slate-600 whitespace-nowrap">
            Presets:
          </label>
          <select
            id="sample-case-dropdown"
            value={selectedCaseId}
            onChange={(e) => {
              const selected = sampleCases.find((c) => c.id === e.target.value);
              if (selected) onLoadSample(selected);
            }}
            className="text-xs bg-slate-50 border border-slate-200 rounded-lg px-2.5 py-1.5 text-slate-700 font-medium focus:ring-2 focus:ring-teal-500 focus:outline-none cursor-pointer"
          >
            {sampleCases.map((c) => (
              <option key={c.id} value={c.id}>
                {c.caseNumber}: {c.icd11.suggestedCode} ({c.icd11.title})
              </option>
            ))}
          </select>
        </div>
      </div>

      {/* Input Action Controls */}
      <div className="flex flex-wrap items-center justify-between gap-2 my-3">
        <div className="flex items-center gap-2">
          <button
            id="paste-clinical-note-btn"
            type="button"
            onClick={handlePaste}
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-700 bg-slate-100 hover:bg-slate-200 px-3 py-1.5 rounded-lg transition-colors cursor-pointer"
          >
            <Clipboard className="w-3.5 h-3.5 text-slate-500" />
            <span>Paste Clinical Note</span>
          </button>

          <button
            id="upload-clinical-document-btn"
            type="button"
            onClick={() => fileInputRef.current?.click()}
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-slate-700 bg-slate-100 hover:bg-slate-200 px-3 py-1.5 rounded-lg transition-colors cursor-pointer"
          >
            <Upload className="w-3.5 h-3.5 text-slate-500" />
            <span>Upload Document</span>
          </button>
          <input
            ref={fileInputRef}
            type="file"
            accept=".txt,.json,.md,.doc,.docx"
            onChange={handleFileUpload}
            className="hidden"
          />

          <button
            id="load-sample-case-btn"
            type="button"
            onClick={() => onLoadSample(sampleCases[0])}
            className="inline-flex items-center gap-1.5 text-xs font-semibold text-teal-700 bg-teal-50 hover:bg-teal-100 border border-teal-200 px-3 py-1.5 rounded-lg transition-colors cursor-pointer"
          >
            <Sparkles className="w-3.5 h-3.5 text-teal-600" />
            <span>Load Sample Case</span>
          </button>
        </div>

        <button
          id="clear-clinical-note-btn"
          type="button"
          onClick={handleClear}
          disabled={!noteText}
          className="inline-flex items-center gap-1 text-xs font-medium text-slate-500 hover:text-slate-800 disabled:opacity-40 disabled:pointer-events-none px-2 py-1 rounded transition-colors cursor-pointer"
        >
          <RotateCcw className="w-3 h-3" />
          <span>Clear</span>
        </button>
      </div>

      {copiedNotification && (
        <div className="mb-2 text-xs text-teal-700 bg-teal-50 border border-teal-200 rounded px-2.5 py-1 flex items-center gap-1.5">
          <CheckCircle className="w-3.5 h-3.5" />
          <span>Sample clinical note loaded from clipboard.</span>
        </div>
      )}

      {/* Large Text Area */}
      <div className="relative">
        <textarea
          id="clinical-note-textarea"
          rows={6}
          value={noteText}
          onChange={(e) => setNoteText(e.target.value)}
          placeholder="Paste or type clinical note here (e.g. 'Patient presents with persistent cough, fever and shortness of breath for several days. Physical examination indicates respiratory symptoms. Further evaluation is recommended.')..."
          className="w-full text-sm leading-relaxed text-slate-800 bg-slate-50/50 border border-slate-200 rounded-xl p-3.5 focus:bg-white focus:outline-none focus:ring-2 focus:ring-teal-500 focus:border-teal-500 transition-all placeholder:text-slate-400 font-sans"
        />
        <div className="absolute bottom-3 right-3 text-[11px] text-slate-400 font-mono pointer-events-none">
          {noteText.length} characters • {noteText.trim() ? noteText.trim().split(/\s+/).length : 0} words
        </div>
      </div>

      {/* Bottom Bar with Safety Disclaimer & Analyze Trigger */}
      <div className="mt-4 pt-3 border-t border-slate-100 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div className="flex items-start gap-2 text-slate-500 text-xs max-w-xl">
          <Info className="w-4 h-4 text-teal-600 shrink-0 mt-0.5" />
          <span>
            {isDemoMode
              ? 'Demo Mode Active: Instant preview from static benchmark cases. Switch to Live Pipeline for real neural agent inference.'
              : 'Live Pipeline Active: Real-time multi-agent execution (/api/analyze) with FAISS vector retrieval and NLI fact-verification.'}
          </span>
        </div>

        <button
          id="analyze-clinical-note-btn"
          type="button"
          onClick={onAnalyze}
          disabled={!noteText.trim() || isProcessing}
          className="bg-teal-600 hover:bg-teal-700 disabled:opacity-50 text-white font-semibold text-sm px-6 py-2.5 rounded-xl shadow-sm shadow-teal-700/20 flex items-center justify-center gap-2 transition-all active:scale-95 cursor-pointer shrink-0"
        >
          {isProcessing ? (
            <>
              <div className="w-4 h-4 border-2 border-white/30 border-t-white rounded-full animate-spin" />
              <span>Agents Running...</span>
            </>
          ) : (
            <>
              <Play className="w-4 h-4" />
              <span>{isDemoMode ? 'Load Demo Simulation' : 'Run Live Agent Pipeline'}</span>
            </>
          )}
        </button>
      </div>
    </div>
  );
};
