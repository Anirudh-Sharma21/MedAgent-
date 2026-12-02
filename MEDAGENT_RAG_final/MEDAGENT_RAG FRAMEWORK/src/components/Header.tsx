import React from 'react';
import { Activity, Sparkles, FileText } from 'lucide-react';

interface HeaderProps {
  activeView: string;
  setActiveView: (view: string) => void;
  onQuickDemo: () => void;
  backendStatus?: 'connected' | 'offline' | 'checking';
  activeProvider?: string;
  isDemoMode?: boolean;
  onToggleDemoMode?: () => void;
  onLogout?: () => void;
  isLoggedIn?: boolean;
}

export const Header: React.FC<HeaderProps> = ({
  activeView,
  setActiveView,
  onQuickDemo,
  backendStatus = 'checking',
  activeProvider = 'CTA Agent',
  isDemoMode = false,
  onToggleDemoMode,
  onLogout,
  isLoggedIn = true,
}) => {
  return (
    <header id="main-application-header" className="bg-white border-b border-slate-200 sticky top-0 z-30 shadow-xs">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo & Brand Identity */}
          <div className="flex items-center gap-3">
            <div
              id="brand-logo-container"
              onClick={() => setActiveView('landing')}
              className="flex items-center gap-2.5 cursor-pointer group"
            >
              <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-teal-600 to-cyan-700 flex items-center justify-center text-white shadow-md shadow-teal-700/20 group-hover:scale-105 transition-transform">
                <div className="relative">
                  <Activity className="w-5 h-5" />
                  <span className="absolute -top-1 -right-1 w-2 h-2 bg-emerald-400 rounded-full animate-ping" />
                  <span className="absolute -top-1 -right-1 w-2 h-2 bg-emerald-400 rounded-full" />
                </div>
              </div>
              <div>
                <div className="flex items-center gap-1.5">
                  <span className="font-bold text-slate-900 text-lg tracking-tight">Med<span className="text-teal-600">Agent</span></span>
                  <span className="text-[10px] font-semibold px-1.5 py-0.5 rounded-full bg-teal-50 text-teal-700 border border-teal-200">
                    ICD-11
                  </span>
                </div>
                <p className="text-[11px] text-slate-500 hidden sm:block leading-none">
                  Explainable Multi-Agent Clinical Documentation & Coding
                </p>
              </div>
            </div>
          </div>

          {/* Quick Nav Switches & Engine Indicators */}
          <div className="flex items-center gap-2 sm:gap-4">
            {/* Mode Toggle Button */}
            {onToggleDemoMode && (
              <button
                id="header-mode-toggle-btn"
                type="button"
                onClick={onToggleDemoMode}
                className={`flex items-center gap-1.5 px-2.5 py-1 rounded-lg text-[11px] font-medium border transition-all cursor-pointer ${
                  isDemoMode
                    ? 'bg-amber-50 text-amber-900 border-amber-300 hover:bg-amber-100'
                    : 'bg-emerald-50 text-emerald-900 border-emerald-300 hover:bg-emerald-100'
                }`}
                title={isDemoMode ? 'Click to switch to Live AI Pipeline' : 'Click to switch to Demo Presets'}
              >
                <span className={`w-2 h-2 rounded-full ${isDemoMode ? 'bg-amber-500' : 'bg-emerald-500 animate-pulse'}`} />
                <span>{isDemoMode ? 'Demo Mode' : 'Live /api Mode'}</span>
              </button>
            )}

            <div className="hidden md:flex items-center gap-1.5 px-2.5 py-1 bg-slate-100/80 rounded-lg text-[11px] text-slate-600 border border-slate-200/70">
              <span className="flex h-2 w-2 relative">
                <span className={`animate-ping absolute inline-flex h-full w-full rounded-full ${backendStatus === 'connected' ? 'bg-emerald-400' : 'bg-amber-400'} opacity-75`}></span>
                <span className={`relative inline-flex rounded-full h-2 w-2 ${backendStatus === 'connected' ? 'bg-emerald-500' : 'bg-amber-500'}`}></span>
              </span>
              <span className="font-medium text-slate-700">Backend:</span>
              <span className="text-slate-500 font-mono">
                {backendStatus === 'connected' ? `Live (${activeProvider})` : 'Offline (Fallback)'}
              </span>
            </div>

            {/* View Switcher */}
            <div className="flex items-center bg-slate-100 p-1 rounded-xl text-xs font-medium border border-slate-200">
              <button
                id="header-nav-landing"
                onClick={() => setActiveView('landing')}
                className={`px-3 py-1.5 rounded-lg transition-all cursor-pointer ${
                  activeView === 'landing'
                    ? 'bg-white text-slate-900 font-semibold shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                Overview
              </button>
              <button
                id="header-nav-workspace"
                onClick={() => setActiveView('workspace')}
                className={`px-3 py-1.5 rounded-lg transition-all cursor-pointer flex items-center gap-1.5 ${
                  activeView === 'workspace' || ['documentation', 'icd11', 'evidence'].includes(activeView)
                    ? 'bg-teal-600 text-white font-semibold shadow-xs'
                    : 'text-slate-600 hover:text-slate-900'
                }`}
              >
                <FileText className="w-3.5 h-3.5" />
                <span>AI Workspace</span>
              </button>
            </div>

            {/* Try Demo Case Button */}
            <button
              id="header-quick-demo-btn"
              onClick={onQuickDemo}
              className="bg-gradient-to-r from-teal-600 to-cyan-600 hover:from-teal-700 hover:to-cyan-700 text-white text-xs sm:text-sm font-semibold px-3.5 py-2 rounded-xl shadow-sm shadow-teal-600/20 flex items-center gap-1.5 transition-all cursor-pointer hover:shadow-md active:scale-95"
            >
              <Sparkles className="w-4 h-4 text-teal-200" />
              <span>Try Demo Case</span>
            </button>

            {isLoggedIn && onLogout && (
              <button
                id="header-logout-btn"
                onClick={onLogout}
                className="px-3 py-2 rounded-xl border border-slate-200 bg-white text-sm font-medium text-slate-700 hover:bg-slate-50 transition-all cursor-pointer"
              >
                Logout
              </button>
            )}
          </div>
        </div>
      </div>
    </header>
  );
};
