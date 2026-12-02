import React from 'react';
import {
  ArrowRight,
  Search,
  Sparkles,
  FileCheck2,
  Database,
  CheckCircle2,
  Cpu,
  Layers,
  Tag,
  FileText,
  Stethoscope
} from 'lucide-react';

interface LandingPageProps {
  onStartWorkspace: () => void;
  onTryDemo: () => void;
}

export const LandingPage: React.FC<LandingPageProps> = ({
  onStartWorkspace,
  onTryDemo
}) => {
  return (
    <div id="landing-page-root" className="min-h-screen bg-gradient-to-b from-slate-50 via-white to-slate-50">
      {/* Hero Section */}
      <section className="pt-12 pb-16 px-4 sm:px-6 lg:px-8 max-w-7xl mx-auto">
        <div className="text-center max-w-4xl mx-auto">
          {/* Subtle Research Tag */}
          <div className="inline-flex items-center gap-2 px-3 py-1.5 rounded-full bg-teal-50 border border-teal-200/80 text-teal-800 text-xs font-semibold mb-6 shadow-2xs">
            <span className="w-2 h-2 rounded-full bg-teal-600 animate-pulse" />
            <span>Clinical AI Decision Support</span>
            <span className="text-teal-300">•</span>
            <span>WHO ICD-11 Compliant</span>
          </div>

          <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold text-slate-900 tracking-tight leading-[1.15]">
            Med<span className="text-teal-600">Agent</span>
          </h1>
          <p className="mt-4 text-xl sm:text-2xl font-medium text-slate-700">
            Explainable AI for Clinical Documentation & ICD-11 Coding
          </p>

          <p className="mt-6 text-base sm:text-lg text-slate-600 max-w-2xl mx-auto leading-relaxed">
            Transform clinical notes into structured, evidence-grounded documentation and ICD-11 coding with a multi-agent AI system designed for accuracy, provenance and transparency.
          </p>

          {/* Action Buttons */}
          <div className="mt-8 flex flex-wrap items-center justify-center gap-4">
            <button
              id="landing-hero-try-btn"
              onClick={onStartWorkspace}
              className="bg-teal-600 hover:bg-teal-700 text-white font-semibold px-6 py-3.5 rounded-xl shadow-md shadow-teal-600/20 flex items-center gap-2 text-base transition-all hover:shadow-lg active:scale-95 cursor-pointer"
            >
              <span>Launch AI Workspace</span>
              <ArrowRight className="w-5 h-5" />
            </button>

            <button
              id="landing-hero-quick-demo-case"
              onClick={onTryDemo}
              className="bg-gradient-to-r from-amber-500 to-amber-600 hover:from-amber-600 hover:to-amber-700 text-white font-semibold px-5 py-3.5 rounded-xl shadow-xs flex items-center gap-2 text-base transition-all active:scale-95 cursor-pointer"
            >
              <Sparkles className="w-5 h-5 text-amber-100" />
              <span>Try Demo Case</span>
            </button>
          </div>

          <div className="mt-4 text-xs text-slate-500 flex items-center justify-center gap-2">
            <CheckCircle2 className="w-4 h-4 text-teal-600" />
            <span>Zero install required • Instant simulated pipeline execution with realistic de-identified EHR cases</span>
          </div>
        </div>

        {/* 3 Simple Highlights Below Hero */}
        <div className="mt-16 grid grid-cols-1 md:grid-cols-3 gap-5">
          <div id="highlight-evidence-grounded" className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-xs hover:shadow-md transition-shadow">
            <div className="w-12 h-12 rounded-xl bg-teal-50 border border-teal-100 flex items-center justify-center text-teal-600 mb-4">
              <Search className="w-6 h-6" />
            </div>
            <h2 className="text-lg font-bold text-slate-900">Evidence-Grounded</h2>
            <p className="mt-2 text-sm text-slate-600 leading-relaxed">
              Every clinical assertion and code candidate is backed by retrieved citations from WHO ICD-11, PubMed, and clinical guidelines.
            </p>
          </div>

          <div id="highlight-multi-agent" className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-xs hover:shadow-md transition-shadow">
            <div className="w-12 h-12 rounded-xl bg-sky-50 border border-sky-100 flex items-center justify-center text-sky-600 mb-4">
              <Layers className="w-6 h-6" />
            </div>
            <h2 className="text-lg font-bold text-slate-900">Multi-Agent Orchestration</h2>
            <p className="mt-2 text-sm text-slate-600 leading-relaxed">
              Decomposed roles for Transcription, Semantic Retrieval, and Coding Synthesis guarantee structured clinical precision.
            </p>
          </div>

          <div id="highlight-icd11" className="bg-white p-6 rounded-2xl border border-slate-200/80 shadow-xs hover:shadow-md transition-shadow">
            <div className="w-12 h-12 rounded-xl bg-emerald-50 border border-emerald-100 flex items-center justify-center text-emerald-600 mb-4">
              <Tag className="w-6 h-6" />
            </div>
            <h2 className="text-lg font-bold text-slate-900">WHO ICD-11 Coding</h2>
            <p className="mt-2 text-sm text-slate-600 leading-relaxed">
              High-accuracy automated diagnostic code suggestions with complete chapter hierarchy, definition, and evidence citations.
            </p>
          </div>
        </div>

        {/* Visual Pipeline Illustration (Clinical Notes → AI Agents → Medical Evidence → Verification → Clinical Documentation + ICD-11) */}
        <div id="pipeline-illustration-card" className="mt-16 bg-white rounded-2xl border border-slate-200 shadow-sm p-6 sm:p-8">
          <div className="text-center max-w-2xl mx-auto mb-8">
            <span className="text-xs font-bold uppercase tracking-wider text-teal-600">The MedAgent Flow</span>
            <h2 className="text-2xl font-bold text-slate-900 mt-1">From Unstructured Notes to Verified Coding</h2>
            <p className="text-sm text-slate-500 mt-1.5">
              How our explainable architecture prevents clinical hallucinations through grounding and self-correction
            </p>
          </div>

          <div className="flex flex-col lg:flex-row items-center justify-between gap-3 relative">
            {/* Step 1: Clinical Notes */}
            <div className="flex-1 w-full bg-slate-50 rounded-xl p-4 border border-slate-200 text-center hover:border-teal-300 transition-colors">
              <div className="w-10 h-10 rounded-lg bg-teal-100 text-teal-700 flex items-center justify-center mx-auto mb-2">
                <FileCheck2 className="w-5 h-5" />
              </div>
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Input</span>
              <h3 className="text-sm font-bold text-slate-900 mt-0.5">Clinical Notes</h3>
              <p className="text-xs text-slate-500 mt-1">Unstructured physician progress & discharge notes</p>
            </div>

            <div className="hidden lg:flex items-center text-slate-400 font-bold">→</div>
            <div className="flex lg:hidden items-center text-slate-400 font-bold py-1">↓</div>

            {/* Step 2: AI Agents */}
            <div className="flex-1 w-full bg-slate-50 rounded-xl p-4 border border-slate-200 text-center hover:border-teal-300 transition-colors">
              <div className="w-10 h-10 rounded-lg bg-sky-100 text-sky-700 flex items-center justify-center mx-auto mb-2">
                <Cpu className="w-5 h-5" />
              </div>
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Orchestration</span>
              <h3 className="text-sm font-bold text-slate-900 mt-0.5">AI Agents</h3>
              <p className="text-xs text-slate-500 mt-1">Transcription & clinical entity extraction</p>
            </div>

            <div className="hidden lg:flex items-center text-slate-400 font-bold">→</div>
            <div className="flex lg:hidden items-center text-slate-400 font-bold py-1">↓</div>

            {/* Step 3: Medical Evidence */}
            <div className="flex-1 w-full bg-slate-50 rounded-xl p-4 border border-slate-200 text-center hover:border-teal-300 transition-colors">
              <div className="w-10 h-10 rounded-lg bg-emerald-100 text-emerald-700 flex items-center justify-center mx-auto mb-2">
                <Database className="w-5 h-5" />
              </div>
              <span className="text-xs font-semibold text-slate-500 uppercase tracking-wide">Retrieval</span>
              <h3 className="text-sm font-bold text-slate-900 mt-0.5">Medical Evidence</h3>
              <p className="text-xs text-slate-500 mt-1">Vector RAG across WHO ICD-11 & PubMed</p>
            </div>

            <div className="hidden lg:flex items-center text-slate-400 font-bold">→</div>
            <div className="flex lg:hidden items-center text-slate-400 font-bold py-1">↓</div>

            {/* Step 4: Clinical Documentation + ICD-11 */}
            <div className="flex-1 w-full bg-teal-50/70 rounded-xl p-4 border border-teal-300 text-center shadow-xs">
              <div className="w-10 h-10 rounded-lg bg-teal-600 text-white flex items-center justify-center mx-auto mb-2">
                <Stethoscope className="w-5 h-5" />
              </div>
              <span className="text-xs font-bold text-teal-700 uppercase tracking-wide">Output</span>
              <h3 className="text-sm font-bold text-slate-900 mt-0.5">Docs + ICD-11</h3>
              <p className="text-xs text-slate-600 mt-1">Structured clinical documentation & diagnostic code</p>
            </div>
          </div>

          {/* Research Contribution Banner */}
          <div className="mt-8 bg-slate-900 text-slate-100 rounded-xl p-5 sm:p-6 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
            <div className="space-y-1 max-w-3xl">
              <div className="flex items-center gap-2 text-teal-400 font-semibold text-xs uppercase tracking-wider">
                <Sparkles className="w-4 h-4" />
                <span>Explainable Clinical Architecture</span>
              </div>
              <p className="text-sm sm:text-base font-medium leading-relaxed text-slate-200">
                “MedAgent structures unstructured notes, retrieves authoritative biomedical evidence, and produces explainable clinical documentation alongside ICD-11 diagnostic coding.”
              </p>
            </div>
            <button
              onClick={onStartWorkspace}
              className="bg-teal-500 hover:bg-teal-400 text-slate-950 font-bold text-xs sm:text-sm px-4 py-2.5 rounded-lg shrink-0 flex items-center gap-1.5 cursor-pointer transition-all active:scale-95"
            >
              <span>Launch Workspace</span>
              <ArrowRight className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Quick Showcase Grid */}
        <div className="mt-12 grid grid-cols-1 md:grid-cols-3 gap-6">
          <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-xs">
            <div className="flex items-center gap-3 mb-3">
              <div className="p-2.5 rounded-xl bg-teal-50 text-teal-700 border border-teal-200">
                <Search className="w-5 h-5" />
              </div>
              <div>
                <h3 className="font-bold text-slate-900 text-base">Claim-Level Grounding</h3>
                <span className="text-xs text-slate-500">Full source provenance</span>
              </div>
            </div>
            <p className="text-xs text-slate-600 leading-relaxed">
              Every sentence in the generated summary is matched to retrieved medical literature with similarity metrics and source citations.
            </p>
          </div>

          <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-xs">
            <div className="flex items-center gap-3 mb-3">
              <div className="p-2.5 rounded-xl bg-sky-50 text-sky-700 border border-sky-200">
                <Tag className="w-5 h-5" />
              </div>
              <div>
                <h3 className="font-bold text-slate-900 text-base">ICD-11 Diagnostic Coding</h3>
                <span className="text-xs text-slate-500">Ontological hierarchy</span>
              </div>
            </div>
            <p className="text-xs text-slate-600 leading-relaxed">
              Automated classification mapped to WHO ICD-11 code trees, providing full chapter, block, and code definitions with confidence scores.
            </p>
          </div>

          <div className="bg-white rounded-2xl p-6 border border-slate-200 shadow-xs">
            <div className="flex items-center gap-3 mb-3">
              <div className="p-2.5 rounded-xl bg-teal-50 text-teal-700 border border-teal-200">
                <FileText className="w-5 h-5" />
              </div>
              <div>
                <h3 className="font-bold text-slate-900 text-base">Structured Clinical Docs</h3>
                <span className="text-xs text-slate-500">SOAP format export</span>
              </div>
            </div>
            <p className="text-xs text-slate-600 leading-relaxed">
              Turn dense narratives into standardized Chief Complaint, HPI, Physical Exam, and Assessment & Plan sections ready for clinician review.
            </p>
          </div>
        </div>
      </section>
    </div>
  );
};
