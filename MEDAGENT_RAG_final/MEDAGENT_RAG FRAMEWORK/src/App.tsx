import React, { useState, useEffect, useRef } from 'react';
import { SAMPLE_CASES } from './data/sampleCases';
import { ClinicalCase, ClinicalDocumentationData } from './types/clinical';
import { Header } from './components/Header';
import { DisclaimerBanner } from './components/DisclaimerBanner';
import { LandingPage } from './components/LandingPage';
import { LoginPage } from './components/LoginPage';
import { WorkspaceFeaturesGrid } from './components/WorkspaceFeaturesGrid';
import { FeatureViewHeader } from './components/FeatureViewHeader';
import { ClinicalNoteInput } from './components/ClinicalNoteInput';
import { ResultsDashboard } from './components/ResultsDashboard';
import { ClinicalDocumentation } from './components/ClinicalDocumentation';
import { ICD11CodingSection } from './components/ICD11CodingSection';
import { EvidencePanel } from './components/EvidencePanel';
import { HistoryView } from './components/HistoryView';
import { AnalyticsView } from './components/AnalyticsView';
import { AlertCircle, RefreshCw, Cpu, CheckCircle2, ArrowRight, ShieldAlert, Sparkles } from 'lucide-react';
import { upsertCaseIntoHistory } from './utils/caseHistory';

export default function App() {
  const [isLoggedIn, setIsLoggedIn] = useState<boolean>(false);
  const [loginError, setLoginError] = useState<string>('');
  const [activeView, setActiveView] = useState<string>('landing');
  const [activeSection, setActiveSection] = useState<string>('documentation');
  const [caseHistory, setCaseHistory] = useState<ClinicalCase[]>(() => [...SAMPLE_CASES]);
  const [currentCase, setCurrentCase] = useState<ClinicalCase>(SAMPLE_CASES[0]);
  const [noteText, setNoteText] = useState<string>(SAMPLE_CASES[0].rawNote);
  const [isProcessing, setIsProcessing] = useState<boolean>(false);
  const [hasAnalyzed, setHasAnalyzed] = useState<boolean>(true);
  const [backendStatus, setBackendStatus] = useState<'connected' | 'offline' | 'checking'>('checking');
  const [activeProvider, setActiveProvider] = useState<string>('detecting');
  const [isDemoMode, setIsDemoMode] = useState<boolean>(false);
  const [apiError, setApiError] = useState<string | null>(null);
  const [loadingStage, setLoadingStage] = useState<number>(1);
  const [elapsedSeconds, setElapsedSeconds] = useState<number>(0);

  const timerRef = useRef<NodeJS.Timeout | null>(null);
  const stageTimerRef = useRef<NodeJS.Timeout | null>(null);

  // Query FastAPI health on mount
  useEffect(() => {
    fetch('/api/health')
      .then((res) => {
        if (!res.ok) throw new Error('Health check failed');
        return res.json();
      })
      .then((data) => {
        if (data.status === 'healthy') {
          setBackendStatus('connected');
          setActiveProvider(data.activeProvider || 'CTA Live');
        }
      })
      .catch(() => {
        setBackendStatus('offline');
      });
  }, []);

  // Timer logic for real network latency states
  useEffect(() => {
    if (isProcessing) {
      setElapsedSeconds(0);
      setLoadingStage(1);

      timerRef.current = setInterval(() => {
        setElapsedSeconds((prev) => +(prev + 0.1).toFixed(1));
      }, 100);

      // Cycle agent pipeline progress visually while waiting for response
      stageTimerRef.current = setInterval(() => {
        setLoadingStage((stage) => (stage < 4 ? stage + 1 : stage));
      }, 800);
    } else {
      if (timerRef.current) clearInterval(timerRef.current);
      if (stageTimerRef.current) clearInterval(stageTimerRef.current);
    }

    return () => {
      if (timerRef.current) clearInterval(timerRef.current);
      if (stageTimerRef.current) clearInterval(stageTimerRef.current);
    };
  }, [isProcessing]);

  // Load a sample case
  const handleLoadSample = (selected: ClinicalCase) => {
    setCurrentCase(selected);
    setCaseHistory((prev) => upsertCaseIntoHistory(prev, selected));
    setNoteText(selected.rawNote);
    setHasAnalyzed(true);
    setApiError(null);
  };

  const handleToggleDemoMode = () => {
    setIsDemoMode((prev) => !prev);
    setApiError(null);
  };

  // Run real analysis through Clinical Transcription Agent or Demo Fallback
  const handleAnalyze = async () => {
    setIsProcessing(true);
    setApiError(null);
    const startTime = Date.now();

    // Demo Mode: instant preview ONLY when the note is one of the built-in samples.
    // Any custom note always goes to the live pipeline so it gets a real ICD-11 code.
    const sampleMatch = SAMPLE_CASES.find((c) => c.rawNote.trim() === noteText.trim());
    if (isDemoMode && sampleMatch) {
      setTimeout(() => {
        const matched = sampleMatch;
        const updatedCase = {
          ...matched,
          rawNote: noteText,
          metrics: {
            ...matched.metrics,
            latencyMs: Date.now() - startTime,
          },
        };
        setCurrentCase(updatedCase);
        setCaseHistory((prev) => upsertCaseIntoHistory(prev, updatedCase));
        setIsProcessing(false);
        setHasAnalyzed(true);
        setTimeout(() => {
          const el = document.getElementById('results-dashboard-root');
          el?.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }, 100);
      }, 400);
      return;
    }

    // Live Mode: Call real /api/analyze multi-agent pipeline
    try {
      const response = await fetch('/api/analyze', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ rawNote: noteText }),
      });

      if (!response.ok) {
        let errorDetail = `Server returned status ${response.status}`;
        try {
          const errJson = await response.json();
          if (errJson.detail) errorDetail = errJson.detail;
        } catch {
          // ignore json parse error
        }
        throw new Error(errorDetail);
      }

      const result = await response.json();
      const latency = Date.now() - startTime;
      const extractedDoc: ClinicalDocumentationData = result.documentation || result;

      const liveCase: ClinicalCase = {
        id: result.id || `case-live-${Date.now()}`,
        caseNumber: result.caseNumber || 'MR-LIVE',
        title: result.title || 'Live Clinical Evaluation',
        date: result.date || new Date().toLocaleString(),
        rawNote: noteText,
        patientAgeGender: result.patientAgeGender || currentCase.patientAgeGender,
        documentation: extractedDoc,
        icd11: result.icd11 || currentCase.icd11,
        evidenceClaims: result.evidenceClaims || [],
        selfCorrection: result.selfCorrection || {
          iterations: 0,
          finalConfidence: result.metrics?.confidence ?? 0,
          steps: [],
        },
        knowledgeGraph: result.knowledgeGraph || currentCase.knowledgeGraph,
        fhirResource: result.fhirResource || {},
        metrics: {
          confidence: result.metrics?.confidence ?? 0,
          sourcesCount: result.metrics?.sourcesCount ?? (result.evidenceClaims?.length || 3),
          claimsVerified: result.metrics?.claimsVerified ?? (result.evidenceClaims?.filter((c: any) => c.status === 'supported').length || 0),
          claimsNeedingReview: result.metrics?.claimsNeedingReview ?? (result.evidenceClaims?.filter((c: any) => c.status !== 'supported').length || 0),
          latencyMs: latency,
        },
      };

      setCurrentCase(liveCase);
      setCaseHistory((prev) => upsertCaseIntoHistory(prev, liveCase));
      setBackendStatus('connected');
      if (result.provider) {
        setActiveProvider(result.provider);
      }
    } catch (err: any) {
      console.warn('FastAPI backend request failed:', err);
      const msg = err?.message || 'Network request failed. Is the FastAPI backend running on port 8000?';
      setApiError(msg);
      setBackendStatus('offline');
    } finally {
      setIsProcessing(false);
      setHasAnalyzed(true);
      setTimeout(() => {
        const el = document.getElementById('results-dashboard-root');
        el?.scrollIntoView({ behavior: 'smooth', block: 'start' });
      }, 100);
    }
  };

  const handleFallbackToDemo = () => {
    setIsDemoMode(true);
    setApiError(null);
    const matched = SAMPLE_CASES.find((c) => c.rawNote.trim() === noteText.trim()) || SAMPLE_CASES[0];
    setCurrentCase(matched);
    setCaseHistory((prev) => upsertCaseIntoHistory(prev, matched));
    setHasAnalyzed(true);
  };

  const handleLogin = ({ email, password }: { email: string; password: string }) => {
    if (!email.trim() || !password.trim()) {
      setLoginError('Please enter both email and password.');
      return;
    }

    setLoginError('');
    setIsLoggedIn(true);
    setActiveView('landing');
  };

  const handleLogout = () => {
    setIsLoggedIn(false);
    setLoginError('');
    setActiveView('landing');
  };

  const handleQuickDemo = () => {
    setActiveView('workspace');
    handleLoadSample(SAMPLE_CASES[0]);
    setTimeout(() => {
      handleAnalyze();
    }, 150);
  };

  const scrollToInput = () => {
    const el = document.getElementById('clinical-note-input-card');
    el?.scrollIntoView({ behavior: 'smooth', block: 'start' });
    const textarea = document.getElementById('clinical-note-textarea');
    textarea?.focus();
  };

  if (!isLoggedIn) {
    return <LoginPage onLogin={handleLogin} loginError={loginError} />;
  }

  return (
    <div id="medagent-rag-app-root" className="min-h-screen flex flex-col bg-slate-50 text-slate-900 selection:bg-teal-100 selection:text-teal-900">
      {/* Top Medical Disclaimer Banner */}
      <DisclaimerBanner />

      {/* Main Header */}
      <Header
        activeView={activeView}
        setActiveView={setActiveView}
        onQuickDemo={handleQuickDemo}
        backendStatus={backendStatus}
        activeProvider={activeProvider}
        isDemoMode={isDemoMode}
        onToggleDemoMode={handleToggleDemoMode}
        onLogout={handleLogout}
        isLoggedIn={isLoggedIn}
      />

      {/* View routing: Landing Page vs Full Workspace Dashboard */}
      {activeView === 'landing' ? (
        <LandingPage
          onStartWorkspace={() => setActiveView('workspace')}
          onTryDemo={handleQuickDemo}
        />
      ) : (
        <div className="max-w-7xl mx-auto w-full px-4 py-8">
          <main className="space-y-6">
            {activeView === 'workspace' && (
              <div className="space-y-6">
                <FeatureViewHeader
                  title="Clinical Workspace"
                  subtitle="Live note review, evidence-grounded ICD-11 coding, and diagnostic verification"
                  activeView="workspace"
                  onBackToGrid={() => setActiveView('landing')}
                  onSelectView={setActiveView}
                  currentCase={currentCase}
                  allCases={caseHistory}
                  onSelectCase={handleLoadSample}
                />
                <div className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
                  <ClinicalNoteInput
                    noteText={noteText}
                    setNoteText={setNoteText}
                    onAnalyze={handleAnalyze}
                    isProcessing={isProcessing}
                    sampleCases={caseHistory}
                    selectedCaseId={currentCase.id}
                    onLoadSample={handleLoadSample}
                    isDemoMode={isDemoMode}
                    onToggleDemoMode={handleToggleDemoMode}
                  />
                  <ResultsDashboard
                    currentCase={currentCase}
                    activeSection={activeSection}
                    setActiveSection={(section) => {
                      setActiveSection(section);
                      if (section === 'evidence') setActiveView('evidence');
                      if (section === 'icd11') setActiveView('icd11');
                      if (section === 'documentation') setActiveView('documentation');
                    }}
                  />
                </div>
                <div className="grid gap-6 xl:grid-cols-[1.1fr_0.9fr]">
                  <ClinicalDocumentation
                    currentCase={currentCase}
                    onViewEvidence={() => setActiveView('evidence')}
                    onViewICD11={() => setActiveView('icd11')}
                  />
                  <ICD11CodingSection
                    currentCase={currentCase}
                    onViewEvidence={() => setActiveView('evidence')}
                  />
                </div>
              </div>
            )}

            {activeView === 'documentation' && (
              <div className="space-y-6">
                <FeatureViewHeader
                  title="Clinical Documentation"
                  subtitle="Review the structured note generated from the active encounter"
                  activeView="documentation"
                  onBackToGrid={() => setActiveView('workspace')}
                  onSelectView={setActiveView}
                  currentCase={currentCase}
                  allCases={caseHistory}
                  onSelectCase={handleLoadSample}
                />
                <ClinicalDocumentation
                  currentCase={currentCase}
                  onViewEvidence={() => setActiveView('evidence')}
                  onViewICD11={() => setActiveView('icd11')}
                />
              </div>
            )}

            {activeView === 'icd11' && (
              <div className="space-y-6">
                <FeatureViewHeader
                  title="ICD-11 Coding"
                  subtitle="Inspect the proposed classification, supporting rationale, and alternatives"
                  activeView="icd11"
                  onBackToGrid={() => setActiveView('workspace')}
                  onSelectView={setActiveView}
                  currentCase={currentCase}
                  allCases={caseHistory}
                  onSelectCase={handleLoadSample}
                />
                <ICD11CodingSection
                  currentCase={currentCase}
                  onViewEvidence={() => setActiveView('evidence')}
                />
              </div>
            )}

            {activeView === 'evidence' && (
              <div className="space-y-6">
                <FeatureViewHeader
                  title="Medical Evidence Grounding"
                  subtitle="Dense vector retrieval (FAISS) across PubMed Central, Cochrane Library, and clinical guidelines"
                  activeView="evidence"
                  onBackToGrid={() => setActiveView('workspace')}
                  onSelectView={setActiveView}
                  currentCase={currentCase}
                  allCases={caseHistory}
                  onSelectCase={handleLoadSample}
                />
                <EvidencePanel claims={currentCase.evidenceClaims} />
              </div>
            )}

            {activeView === 'history' && (
              <div className="space-y-6">
                <FeatureViewHeader
                  title="Case History & Cohort Library"
                  subtitle="Browse and compare pre-processed clinical benchmark cases across clinical domains"
                  activeView="history"
                  onBackToGrid={() => setActiveView('workspace')}
                  onSelectView={setActiveView}
                  currentCase={currentCase}
                  allCases={caseHistory}
                  onSelectCase={handleLoadSample}
                />
                <HistoryView
                  cases={caseHistory}
                  currentCaseId={currentCase.id}
                  onSelectCase={(c) => {
                    handleLoadSample(c);
                    setActiveView('workspace');
                  }}
                />
              </div>
            )}

            {activeView === 'analytics' && (
              <div className="space-y-6">
                <FeatureViewHeader
                  title="Analytics & Accuracy Metrics"
                  subtitle="Cohort evaluation, chapter distribution, confidence calibration, and performance benchmarks"
                  activeView="analytics"
                  onBackToGrid={() => setActiveView('workspace')}
                  onSelectView={setActiveView}
                  currentCase={currentCase}
                  allCases={caseHistory}
                  onSelectCase={handleLoadSample}
                />
                <AnalyticsView />
              </div>
            )}
          </main>
        </div>
      )}

      {/* Footer */}
      <footer className="bg-white border-t border-slate-200 py-6 px-4 text-center text-xs text-slate-500 mt-auto">
        <div className="max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center gap-2">
            <span className="font-bold text-slate-800">MedAgent</span>
            <span>•</span>
            <span>Explainable Multi-Agent Clinical Documentation & ICD-11 Coding</span>
          </div>
          <div className="flex items-center gap-4 text-slate-500">
            <span>WHO ICD-11 MMS</span>
            <span>•</span>
            <span>Vector RAG Grounded</span>
            <span>•</span>
            <span>Clinical Decision Support</span>
          </div>
        </div>
      </footer>
    </div>
  );
}
