import React, { useState, useEffect } from 'react';
import {
  BarChart3,
  CheckCircle2,
  Sparkles,
  TrendingUp,
  Database,
  Tag,
  Info,
  ShieldCheck,
  Download,
  Zap,
  RotateCcw,
  AlertTriangle,
  FileSpreadsheet
} from 'lucide-react';
import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  Cell,
  AreaChart,
  Area,
  CartesianGrid
} from 'recharts';
import { REAL_ANALYTICS_DATA } from '../data/analyticsData';

export const AnalyticsView: React.FC = () => {
  const [data, setData] = useState(REAL_ANALYTICS_DATA);
  const [isLiveFetched, setIsLiveFetched] = useState<boolean>(false);

  // Attempt to fetch fresh live evaluation metrics from /api/analytics
  useEffect(() => {
    fetch('/api/analytics')
      .then((res) => {
        if (!res.ok) throw new Error('Could not fetch analytics');
        return res.json();
      })
      .then((liveData) => {
        if (liveData && liveData.summary && liveData.hallucinationMetrics) {
          setData(liveData);
          setIsLiveFetched(true);
        }
      })
      .catch((err) => {
        // Gracefully use synchronized REAL_ANALYTICS_DATA
        console.info('Using locally synchronized evaluation metrics:', err);
      });
  }, []);

  const { summary, hallucinationMetrics, chapterDistribution, confidenceDistribution, evidenceSources } = data;

  // Hallucination Before vs After Chart Data
  const hallucinationComparisonData = [
    {
      stage: 'Initial Extraction (Draft)',
      ungroundedRate: hallucinationMetrics?.preCorrectionRate ?? 19.6,
      verifiedRate: +(100 - (hallucinationMetrics?.preCorrectionRate ?? 19.6)).toFixed(1),
      count: hallucinationMetrics?.preCorrectionCount ?? 11,
    },
    {
      stage: 'After MedAgent RGVR Loop',
      ungroundedRate: hallucinationMetrics?.postCorrectionRate ?? 0.0,
      verifiedRate: +(100 - (hallucinationMetrics?.postCorrectionRate ?? 0.0)).toFixed(1),
      count: hallucinationMetrics?.postCorrectionCount ?? 0,
    },
  ];

  const handleDownloadCsv = () => {
    window.open('/api/analytics/csv', '_blank');
  };

  return (
    <div id="analytics-dashboard-root" className="space-y-6">
      {/* Header Banner */}
      <div className="bg-white rounded-2xl border border-slate-200/90 shadow-xs p-6">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-4 border-b border-slate-100">
          <div>
            <div className="flex items-center gap-2">
              <div className="p-1.5 rounded-lg bg-teal-50 text-teal-700">
                <BarChart3 className="w-5 h-5" />
              </div>
              <h2 className="text-xl font-bold text-slate-900">Empirical Research Evaluation</h2>
              <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-teal-50 text-teal-800 border border-teal-200">
                Held-Out Benchmark Cohort (18 Cases)
              </span>
              {isLiveFetched && (
                <span className="text-[10px] font-medium px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200">
                  Live API Synced
                </span>
              )}
            </div>
            <p className="text-xs text-slate-500 mt-1">
              Rigorous quantitative evaluation of hallucination reduction (NLI Cross-Encoder), ICD-11 coding accuracy against ground truth, and self-correction convergence.
            </p>
          </div>

          <button
            id="download-eval-csv-btn"
            type="button"
            onClick={handleDownloadCsv}
            className="inline-flex items-center gap-2 text-xs font-semibold px-3.5 py-2 rounded-xl bg-slate-900 hover:bg-slate-800 text-white shadow-xs cursor-pointer transition-all active:scale-95 shrink-0"
          >
            <FileSpreadsheet className="w-4 h-4 text-emerald-400" />
            <span>Export CSV Dataset Report</span>
          </button>
        </div>

        {/* 4 Hero KPI Cards Supporting Abstract Claims */}
        <div className="mt-5 grid grid-cols-2 lg:grid-cols-4 gap-3.5">
          {/* KPI 1: Hallucination Reduction */}
          <div className="bg-emerald-50/70 p-4 rounded-xl border border-emerald-200/90 relative overflow-hidden">
            <span className="text-[10px] font-bold uppercase tracking-wider text-emerald-800 flex items-center justify-between">
              <span>Hallucination Reduction</span>
              <ShieldCheck className="w-3.5 h-3.5 text-emerald-600" />
            </span>
            <div className="text-2xl font-black text-emerald-700 mt-1 font-mono">
              -{summary.hallucinationReductionPercentage}
            </div>
            <div className="text-[11px] text-emerald-800 mt-0.5 font-medium">
              {summary.preCorrectionHallucinationRate} → {summary.postCorrectionHallucinationRate}
            </div>
            <p className="text-[10px] text-slate-500 mt-1">NLI Cross-Encoder Refuted</p>
          </div>

          {/* KPI 2: ICD-11 Accuracy */}
          <div className="bg-teal-50/70 p-4 rounded-xl border border-teal-200/90 relative overflow-hidden">
            <span className="text-[10px] font-bold uppercase tracking-wider text-teal-800 flex items-center justify-between">
              <span>ICD-11 Coding Accuracy</span>
              <Tag className="w-3.5 h-3.5 text-teal-600" />
            </span>
            <div className="text-2xl font-black text-teal-700 mt-1 font-mono">
              {summary.icd11CodingAccuracy}
            </div>
            <div className="text-[11px] text-teal-800 mt-0.5 font-medium">
              Top-1 Match vs Ground Truth
            </div>
            <p className="text-[10px] text-slate-500 mt-1">WHO MMS Linearization</p>
          </div>

          {/* KPI 3: Self-Correction Convergence */}
          <div className="bg-sky-50/70 p-4 rounded-xl border border-sky-200/90 relative overflow-hidden">
            <span className="text-[10px] font-bold uppercase tracking-wider text-sky-800 flex items-center justify-between">
              <span>RGVR Loop Iterations</span>
              <RotateCcw className="w-3.5 h-3.5 text-sky-600" />
            </span>
            <div className="text-2xl font-black text-sky-700 mt-1 font-mono">
              {summary.averageSelfCorrectionIterations}
            </div>
            <div className="text-[11px] text-sky-800 mt-0.5 font-medium">
              Avg Iterations / Case
            </div>
            <p className="text-[10px] text-slate-500 mt-1">Max bound: 3 iterations</p>
          </div>

          {/* KPI 4: Mean Latency */}
          <div className="bg-purple-50/70 p-4 rounded-xl border border-purple-200/90 relative overflow-hidden">
            <span className="text-[10px] font-bold uppercase tracking-wider text-purple-800 flex items-center justify-between">
              <span>Pipeline Latency</span>
              <Zap className="w-3.5 h-3.5 text-purple-600" />
            </span>
            <div className="text-2xl font-black text-purple-700 mt-1 font-mono">
              {summary.meanLatencyMs}ms
            </div>
            <div className="text-[11px] text-purple-800 mt-0.5 font-medium">
              Median: {summary.medianLatencyMs}ms
            </div>
            <p className="text-[10px] text-slate-500 mt-1">End-to-end multi-agent</p>
          </div>
        </div>
      </div>

      {/* Hero Section: Hallucination Reduction Evidence (Before vs After Self-Correction) */}
      <div className="bg-white rounded-2xl border border-slate-200/90 shadow-xs p-6 space-y-4">
        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-3 border-b border-slate-100">
          <div>
            <div className="flex items-center gap-2">
              <ShieldCheck className="w-5 h-5 text-emerald-600" />
              <h3 className="font-bold text-slate-900 text-base">
                Empirical Evidence: Hallucination Rate Reduction (Pre vs Post Self-Correction)
              </h3>
            </div>
            <p className="text-xs text-slate-500 mt-0.5">
              Evaluated on {hallucinationMetrics.totalClaimsEvaluated} candidate assertions across 18 held-out clinical cases with deliberate unsupported pathogen and intervention assertions.
            </p>
          </div>

          <div className="flex items-center gap-2 text-xs">
            <span className="px-2.5 py-1 rounded-lg bg-emerald-100/70 text-emerald-800 font-semibold font-mono">
              {hallucinationMetrics.claimsCorrected} claims resolved
            </span>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 pt-2">
          {/* Left Chart: Stacked Bar of Grounded vs Ungrounded */}
          <div className="lg:col-span-2 h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={hallucinationComparisonData}
                layout="vertical"
                margin={{ top: 10, right: 30, left: 40, bottom: 10 }}
              >
                <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#f1f5f9" />
                <XAxis type="number" unit="%" domain={[0, 100]} tick={{ fontSize: 11 }} />
                <YAxis dataKey="stage" type="category" tick={{ fontSize: 11 }} width={160} />
                <Tooltip
                  formatter={(val: any, name: any) => [`${val}%`, name]}
                  contentStyle={{ backgroundColor: '#0f172a', borderRadius: '8px', color: '#fff', fontSize: '11px' }}
                />
                <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }} />
                <Bar dataKey="verifiedRate" name="Evidence-Grounded Claims (%)" stackId="a" fill="#0d9488" radius={[0, 0, 0, 0]} />
                <Bar dataKey="ungroundedRate" name="Ungrounded / Hallucinated Claims (%)" stackId="a" fill="#f43f5e" radius={[0, 6, 6, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Right Summary Table */}
          <div className="bg-slate-50 rounded-xl p-4 border border-slate-200 flex flex-col justify-between space-y-3">
            <div>
              <h4 className="text-xs font-bold uppercase tracking-wider text-slate-600 mb-2">
                Quantitative Delta
              </h4>
              <div className="space-y-2 text-xs">
                <div className="flex justify-between py-1 border-b border-slate-200">
                  <span className="text-slate-500">Draft Hallucination Rate:</span>
                  <span className="font-mono font-bold text-rose-600">{summary.preCorrectionHallucinationRate}</span>
                </div>
                <div className="flex justify-between py-1 border-b border-slate-200">
                  <span className="text-slate-500">Post-RGVR Hallucination Rate:</span>
                  <span className="font-mono font-bold text-emerald-600">{summary.postCorrectionHallucinationRate}</span>
                </div>
                <div className="flex justify-between py-1 border-b border-slate-200">
                  <span className="text-slate-500">Net Hallucination Reduction:</span>
                  <span className="font-mono font-bold text-emerald-700">-{summary.hallucinationReductionPercentage}</span>
                </div>
                <div className="flex justify-between py-1 border-b border-slate-200">
                  <span className="text-slate-500">Total Claims Evaluated:</span>
                  <span className="font-mono font-semibold text-slate-800">{hallucinationMetrics.totalClaimsEvaluated}</span>
                </div>
                <div className="flex justify-between py-1">
                  <span className="text-slate-500">Audit & Corrected:</span>
                  <span className="font-mono font-semibold text-teal-700">{hallucinationMetrics.claimsCorrected} claims</span>
                </div>
              </div>
            </div>

            <div className="p-2.5 bg-emerald-50 rounded-lg border border-emerald-200 text-[11px] text-emerald-800 flex items-start gap-1.5">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-600 shrink-0 mt-0.5" />
              <span>
                Iterative critique & re-retrieval effectively suppressed all draft contradictory assertions (e.g. unconfirmed Legionella or immediate intubation claims).
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Grid of Diagnostic & Corpus Analytics */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Chart 1: Chapter Distribution */}
        <div className="bg-white rounded-2xl border border-slate-200/90 shadow-xs p-6 space-y-4">
          <div className="flex items-center justify-between pb-2 border-b border-slate-100">
            <div>
              <h3 className="font-bold text-slate-900 text-sm">ICD-11 Chapter Distribution</h3>
              <p className="text-xs text-slate-500">Encounter frequency across held-out diagnostic test cases</p>
            </div>
            <span className="text-xs font-mono bg-teal-50 text-teal-700 px-2 py-0.5 rounded">
              WHO MMS
            </span>
          </div>

          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chapterDistribution} margin={{ top: 10, right: 10, left: -20, bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                <XAxis dataKey="chapter" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip
                  formatter={(val: any) => [`${val} encounters`, 'Cases']}
                  contentStyle={{ backgroundColor: '#0f172a', borderRadius: '8px', color: '#fff', fontSize: '11px' }}
                />
                <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                  {chapterDistribution.map((entry, index) => (
                    <Cell key={`cell-${index}`} fill={entry.fill} />
                  ))}
                </Bar>
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Chart 2: Confidence Distribution */}
        <div className="bg-white rounded-2xl border border-slate-200/90 shadow-xs p-6 space-y-4">
          <div className="flex items-center justify-between pb-2 border-b border-slate-100">
            <div>
              <h3 className="font-bold text-slate-900 text-sm">Confidence Score Distribution</h3>
              <p className="text-xs text-slate-500">Model certainty across evaluated clinical documentation sets</p>
            </div>
            <span className="text-xs font-mono bg-sky-50 text-sky-700 px-2 py-0.5 rounded">
              Mean: {summary.averageConfidence}%
            </span>
          </div>

          <div className="h-64 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={confidenceDistribution} margin={{ top: 10, right: 10, left: -20, bottom: 0 }}>
                <defs>
                  <linearGradient id="colorConfidence" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#0d9488" stopOpacity={0.4} />
                    <stop offset="95%" stopColor="#0d9488" stopOpacity={0.0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
                <XAxis dataKey="range" tick={{ fontSize: 11 }} />
                <YAxis tick={{ fontSize: 11 }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0f172a', borderRadius: '8px', color: '#fff', fontSize: '11px' }}
                />
                <Area type="monotone" dataKey="cases" name="Cases" stroke="#0d9488" strokeWidth={2.5} fillOpacity={1} fill="url(#colorConfidence)" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Evidence Source Distribution */}
      <div className="bg-white rounded-2xl border border-slate-200/90 shadow-xs p-6 space-y-4">
        <div className="flex items-center justify-between pb-2 border-b border-slate-100">
          <div>
            <h3 className="font-bold text-slate-900 text-sm">Medical Evidence Sources & Vector Relevance</h3>
            <p className="text-xs text-slate-500">Breakdown of retrieved biomedical citations and mean cosine similarity</p>
          </div>
          <span className="text-xs font-mono bg-indigo-50 text-indigo-700 px-2 py-0.5 rounded">
            Dense Vector FAISS
          </span>
        </div>

        <div className="h-64 w-full">
          <ResponsiveContainer width="100%" height="100%">
            <BarChart data={evidenceSources} margin={{ top: 10, right: 20, left: -10, bottom: 10 }}>
              <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#f1f5f9" />
              <XAxis dataKey="source" tick={{ fontSize: 10 }} />
              <YAxis yAxisId="left" orientation="left" stroke="#0284c7" tick={{ fontSize: 11 }} />
              <YAxis yAxisId="right" orientation="right" stroke="#0d9488" tick={{ fontSize: 11 }} unit="%" />
              <Tooltip
                contentStyle={{ backgroundColor: '#0f172a', borderRadius: '8px', color: '#fff', fontSize: '11px' }}
              />
              <Legend wrapperStyle={{ fontSize: '11px', paddingTop: '10px' }} />
              <Bar yAxisId="left" dataKey="citations" name="Retrieved Citations" fill="#0284c7" radius={[4, 4, 0, 0]} />
              <Bar yAxisId="right" dataKey="relevanceScore" name="Mean Relevance Score (%)" fill="#0d9488" radius={[4, 4, 0, 0]} />
            </BarChart>
          </ResponsiveContainer>
        </div>

        <div className="p-3 bg-slate-50 rounded-lg text-xs text-slate-600 flex items-center gap-2">
          <Info className="w-4 h-4 text-teal-600 shrink-0" />
          <span>
            <strong>Research Methodology:</strong> Benchmarked across 18 held-out clinical progress notes with sentence-transformers dense vector embeddings and Cross-Encoder NLI fact-verification. ICD-11 coding achieved {summary.icd11CodingAccuracy} Top-1 accuracy against clinician gold standard.
          </span>
        </div>
      </div>
    </div>
  );
};
