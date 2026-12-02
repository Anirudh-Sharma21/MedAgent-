import React, { useState } from 'react';
import {
  Search,
  CheckCircle2,
  AlertCircle,
  ChevronDown,
  ChevronUp,
  Database,
  ExternalLink,
  BookOpen,
  Sparkles,
  ShieldCheck,
  Percent
} from 'lucide-react';
import { ClaimVerification } from '../types/clinical';

interface EvidencePanelProps {
  claims: ClaimVerification[];
}

export const EvidencePanel: React.FC<EvidencePanelProps> = ({ claims }) => {
  const [expandedClaimId, setExpandedClaimId] = useState<string | null>(claims[0]?.id || null);
  const [filter, setFilter] = useState<'all' | 'supported' | 'needs_review'>('all');

  const filteredClaims = claims.filter((c) => {
    if (filter === 'supported') return c.status === 'supported';
    if (filter === 'needs_review') return c.status === 'needs_review' || c.status === 'corrected';
    return true;
  });

  const getSourceBadgeColor = (sourceType: string) => {
    switch (sourceType) {
      case 'WHO ICD-11':
        return 'bg-teal-50 text-teal-800 border-teal-200';
      case 'PubMed Central':
        return 'bg-sky-50 text-sky-800 border-sky-200';
      case 'Cochrane Library':
        return 'bg-indigo-50 text-indigo-800 border-indigo-200';
      case 'UpToDate Clinical':
        return 'bg-purple-50 text-purple-800 border-purple-200';
      default:
        return 'bg-slate-50 text-slate-700 border-slate-200';
    }
  };

  return (
    <div id="evidence-panel-root" className="bg-white rounded-2xl border border-slate-200/90 shadow-xs p-6 space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-slate-100">
        <div>
          <div className="flex items-center gap-2">
            <div className="p-1.5 rounded-lg bg-teal-50 text-teal-700">
              <Search className="w-5 h-5" />
            </div>
            <h2 className="text-xl font-bold text-slate-900">Evidence Behind the Result</h2>
            <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
              Factual Grounding
            </span>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Every clinical claim is cross-referenced with peer-reviewed biomedical literature and official WHO ICD-11 definitions to eradicate hallucination.
          </p>
        </div>

        {/* Filter Pills */}
        <div className="flex items-center gap-1.5 bg-slate-100 p-1 rounded-xl text-xs">
          <button
            onClick={() => setFilter('all')}
            className={`px-2.5 py-1 rounded-lg font-medium cursor-pointer transition-all ${
              filter === 'all' ? 'bg-white text-slate-900 shadow-2xs font-semibold' : 'text-slate-600'
            }`}
          >
            All ({claims.length})
          </button>
          <button
            onClick={() => setFilter('supported')}
            className={`px-2.5 py-1 rounded-lg font-medium cursor-pointer transition-all ${
              filter === 'supported' ? 'bg-white text-emerald-800 shadow-2xs font-semibold' : 'text-slate-600'
            }`}
          >
            Supported ({claims.filter((c) => c.status === 'supported').length})
          </button>
          <button
            onClick={() => setFilter('needs_review')}
            className={`px-2.5 py-1 rounded-lg font-medium cursor-pointer transition-all ${
              filter === 'needs_review' ? 'bg-white text-amber-800 shadow-2xs font-semibold' : 'text-slate-600'
            }`}
          >
            Audited / Refined ({claims.filter((c) => c.status !== 'supported').length})
          </button>
        </div>
      </div>

      {/* Claims List */}
      <div className="space-y-4">
        {filteredClaims.map((item, idx) => {
          const isExpanded = expandedClaimId === item.id;
          const isSupported = item.status === 'supported';

          return (
            <div
              key={item.id}
              id={`evidence-claim-card-${item.id}`}
              className={`rounded-xl border transition-all ${
                isExpanded ? 'border-teal-300 ring-1 ring-teal-200/60 shadow-xs' : 'border-slate-200 hover:border-slate-300'
              } overflow-hidden`}
            >
              {/* Card Summary Header */}
              <div
                onClick={() => setExpandedClaimId(isExpanded ? null : item.id)}
                className="p-4 bg-white hover:bg-slate-50/50 cursor-pointer flex items-start justify-between gap-4"
              >
                <div className="space-y-1.5 flex-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="text-xs font-mono font-bold text-slate-400">#{idx + 1}</span>
                    <span
                      className={`text-[11px] font-semibold px-2 py-0.5 rounded-full border ${getSourceBadgeColor(
                        item.sourceType
                      )}`}
                    >
                      {item.sourceType}
                    </span>
                    <span
                      className={`text-[11px] font-semibold px-2 py-0.5 rounded-full flex items-center gap-1 ${
                        isSupported
                          ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                          : 'bg-amber-50 text-amber-800 border border-amber-200'
                      }`}
                    >
                      {isSupported ? (
                        <>
                          <CheckCircle2 className="w-3 h-3 text-emerald-600" />
                          <span>✓ Supported</span>
                        </>
                      ) : (
                        <>
                          <AlertCircle className="w-3 h-3 text-amber-600" />
                          <span>⚠ Audited & Self-Corrected</span>
                        </>
                      )}
                    </span>
                    <span className="text-[11px] text-slate-500 font-mono">
                      Relevance: {(item.relevanceScore * 100).toFixed(0)}%
                    </span>
                  </div>

                  {/* The Claim */}
                  <div className="text-sm font-semibold text-slate-900 leading-snug">
                    <span className="text-slate-400 font-normal mr-1.5">Claim:</span>
                    “{item.claim}”
                  </div>
                </div>

                <div className="shrink-0 pt-1 text-slate-400">
                  {isExpanded ? <ChevronUp className="w-4 h-4" /> : <ChevronDown className="w-4 h-4" />}
                </div>
              </div>

              {/* Expandable Grounding Pipeline Details */}
              {isExpanded && (
                <div className="p-4 bg-slate-50/70 border-t border-slate-100 text-xs space-y-3">
                  {/* Step 1: Retrieved Evidence */}
                  <div className="bg-white p-3.5 rounded-lg border border-slate-200">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-teal-700 block mb-1">
                      Retrieved Biomedical Evidence Snippet
                    </span>
                    <p className="text-slate-800 font-medium leading-relaxed italic bg-teal-50/30 p-2.5 rounded border border-teal-100">
                      “{item.retrievedEvidence}”
                    </p>
                    <div className="mt-2 flex items-center justify-between text-[11px] text-slate-500">
                      <span>Source: <strong className="text-slate-700">{item.source}</strong></span>
                      <span className="font-mono text-teal-700">Cosine Similarity: {item.technicalDetails.cosineSimilarity}</span>
                    </div>
                  </div>

                  {/* Step 2: Plain Language Explanation */}
                  <div className="bg-white p-3.5 rounded-lg border border-slate-200">
                    <span className="text-[10px] font-bold uppercase tracking-wider text-slate-500 block mb-1">
                      Plain-Language Verification Explanation
                    </span>
                    <p className="text-slate-700 leading-relaxed">
                      {item.plainExplanation}
                    </p>
                  </div>

                  {/* Step 3: Technical Telemetry (Collapsible or visible) */}
                  <div className="p-2.5 rounded-lg bg-slate-100/70 border border-slate-200 text-[11px] font-mono text-slate-600 flex flex-wrap items-center justify-between gap-2">
                    <div>NLI Verdict: <strong className="text-slate-800">{item.nliResult}</strong></div>
                    <div>Token Overlap: <strong className="text-slate-800">{item.technicalDetails.tokenOverlap}</strong></div>
                    <div>Model: <strong className="text-slate-800">{item.technicalDetails.model}</strong></div>
                    <div>FAISS Inner Product: <strong className="text-slate-800">{item.technicalDetails.faissIndexScore}</strong></div>
                  </div>
                </div>
              )}
            </div>
          );
        })}
      </div>
    </div>
  );
};
