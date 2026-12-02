import React, { useState } from 'react';
import { AlertCircle, ShieldAlert, X, ChevronDown, ChevronUp } from 'lucide-react';

export const DisclaimerBanner: React.FC = () => {
  const [expanded, setExpanded] = useState(false);
  const [dismissed, setDismissed] = useState(false);

  if (dismissed) return null;

  return (
    <div id="medical-disclaimer-banner" className="bg-amber-50/95 border-b border-amber-200/80 px-4 py-2 text-xs text-amber-900 transition-all">
      <div className="max-w-7xl mx-auto flex items-center justify-between gap-3">
        <div className="flex items-center gap-2 flex-1">
          <ShieldAlert className="w-4 h-4 text-amber-600 shrink-0" />
          <p className="font-medium">
            <span className="font-semibold text-amber-950">Research & Decision-Support Prototype:</span>{' '}
            MedAgent does not replace professional clinical judgment. All generated documentation and ICD-11 codes must be verified by a licensed healthcare practitioner.
          </p>
        </div>
        <div className="flex items-center gap-2 shrink-0">
          <button
            id="toggle-disclaimer-details"
            onClick={() => setExpanded(!expanded)}
            className="text-amber-800 hover:text-amber-950 underline flex items-center gap-0.5 cursor-pointer font-medium"
          >
            {expanded ? 'Less' : 'Learn more'}
            {expanded ? <ChevronUp className="w-3 h-3" /> : <ChevronDown className="w-3 h-3" />}
          </button>
          <button
            id="dismiss-disclaimer"
            onClick={() => setDismissed(true)}
            aria-label="Dismiss disclaimer"
            className="text-amber-700 hover:text-amber-950 p-0.5 rounded cursor-pointer"
          >
            <X className="w-3.5 h-3.5" />
          </button>
        </div>
      </div>
      {expanded && (
        <div className="max-w-7xl mx-auto mt-2 pt-2 border-t border-amber-200 text-amber-850 text-xs leading-relaxed">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-3">
            <div className="bg-white/60 p-2.5 rounded border border-amber-200/60">
              <span className="font-semibold text-amber-950 block mb-1">De-Identified Demo Data</span>
              All clinical notes and patient records in this demonstration are synthetic or strictly de-identified in compliance with HIPAA Safe Harbor and MIMIC-IV protocol.
            </div>
            <div className="bg-white/60 p-2.5 rounded border border-amber-200/60">
              <span className="font-semibold text-amber-950 block mb-1">Explainable Fact-Grounding</span>
              Every clinical assertion and ICD-11 code candidate is paired with verbatim passages from WHO ICD-11, PubMed, and medical guidelines to facilitate peer review.
            </div>
            <div className="bg-white/60 p-2.5 rounded border border-amber-200/60">
              <span className="font-semibold text-amber-950 block mb-1">Human-in-the-Loop</span>
              Autonomous clinical deployment is strictly contraindicated. AI documentation serves as an evidence-grounded drafting assistant for certified medical coders and physicians.
            </div>
          </div>
        </div>
      )}
    </div>
  );
};
