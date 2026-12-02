import React, { useState } from 'react';
import { ArrowRight, Eye, EyeOff, ShieldCheck } from 'lucide-react';

interface LoginPageProps {
  onLogin: (credentials: { email: string; password: string }) => void;
  loginError?: string;
}

export const LoginPage: React.FC<LoginPageProps> = ({
  onLogin,
  loginError,
}) => {
  const [email, setEmail] = useState('name@clinic.org');
  const [password, setPassword] = useState('');
  const [showPassword, setShowPassword] = useState(false);

  const handleSubmit = (event: React.FormEvent) => {
    event.preventDefault();
    onLogin({ email, password });
  };

  return (
    <div className="min-h-screen bg-[#edf2f1] text-slate-900">
      <div className="min-h-screen grid grid-cols-1 lg:grid-cols-2">
        <section className="relative overflow-hidden bg-gradient-to-br from-[#0c8a8a] via-[#0c9da3] to-[#0ca4a4] px-6 py-8 sm:px-10 lg:px-14 lg:py-10">
          <div className="absolute inset-0 opacity-25 bg-[radial-gradient(circle_at_top_left,_rgba(255,255,255,0.2),_transparent_40%)]" />

          <div className="relative z-10 flex h-full flex-col justify-between">
            <div className="flex items-center gap-3 text-white">
              <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-white/10 shadow-inner backdrop-blur-sm ring-1 ring-white/20">
                <div className="flex h-6 w-6 items-center justify-center rounded-full bg-white/20 text-lg font-bold">M</div>
              </div>
              <div>
                <div className="text-2xl font-bold tracking-tight">MedAgent</div>
                <div className="text-[10px] uppercase tracking-[0.18em] text-teal-100">Clinical Workspace</div>
              </div>
            </div>

            <div className="max-w-xl py-10">
              <div className="mb-5 text-[11px] uppercase tracking-[0.22em] text-teal-100/90">Clinical Records</div>
              <h1 className="text-5xl font-light leading-[1.05] text-white sm:text-6xl">
                A clear place for the
                <span className="mt-2 block font-semibold">work of care.</span>
              </h1>

              <div className="mt-10 h-px w-20 bg-white/50" />

              <div className="mt-8 flex items-center gap-3 text-sm text-teal-50/90">
                <span>Documentation</span>
                <span className="text-teal-100/60">/</span>
                <span>Evidence review</span>
                <span className="text-teal-100/60">/</span>
                <span>ICD-11</span>
              </div>
            </div>

            <div className="flex items-center gap-3 text-sm text-teal-50/90">
              <div className="rounded-lg border border-white/20 bg-white/10 px-3 py-2 text-xs font-medium">
                MedAgent Clinical Workspace
              </div>
            </div>
          </div>
        </section>

        <section className="flex items-center justify-center bg-[linear-gradient(135deg,_#f5f5f3,_#ecefe9)] px-6 py-10 sm:px-12 lg:px-16">
          <div className="w-full max-w-md">
            <div className="mb-7 text-center lg:text-left">
              <h2 className="text-4xl font-light text-slate-700">Welcome back</h2>
              <div className="mt-4 text-xl font-semibold text-slate-900">Sign in</div>
              <p className="mt-3 text-sm text-slate-500">
                Enter your details to continue to the clinical workspace.
              </p>
            </div>

            <form onSubmit={handleSubmit} className="space-y-5">
              <div>
                <label htmlFor="email" className="mb-2 block text-sm font-medium text-slate-700">
                  Email address
                </label>
                <input
                  id="email"
                  type="email"
                  value={email}
                  onChange={(event) => setEmail(event.target.value)}
                  className="w-full rounded-xl border border-slate-300 bg-white/80 px-3.5 py-3 text-base text-slate-800 shadow-sm outline-none transition focus:border-teal-500 focus:ring-2 focus:ring-teal-200"
                  placeholder="name@clinic.org"
                  autoComplete="email"
                />
              </div>

              <div>
                <div className="mb-2 flex items-center justify-between">
                  <label htmlFor="password" className="text-sm font-medium text-slate-700">
                    Password
                  </label>
                  <button
                    type="button"
                    className="text-xs font-medium text-slate-500 hover:text-slate-700"
                    onClick={() => setPassword('')}
                  >
                    Forgot password?
                  </button>
                </div>

                <div className="relative">
                  <input
                    id="password"
                    type={showPassword ? 'text' : 'password'}
                    value={password}
                    onChange={(event) => setPassword(event.target.value)}
                    className="w-full rounded-xl border border-slate-300 bg-white/80 px-3.5 py-3 pr-11 text-base text-slate-800 shadow-sm outline-none transition focus:border-teal-500 focus:ring-2 focus:ring-teal-200"
                    placeholder="Enter your password"
                    autoComplete="current-password"
                  />
                  <button
                    type="button"
                    aria-label={showPassword ? 'Hide password' : 'Show password'}
                    onClick={() => setShowPassword((current) => !current)}
                    className="absolute inset-y-0 right-3 flex items-center text-slate-500 transition hover:text-slate-700"
                  >
                    {showPassword ? <EyeOff className="h-4 w-4" /> : <Eye className="h-4 w-4" />}
                  </button>
                </div>
              </div>

              {loginError && (
                <div className="rounded-lg border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">
                  {loginError}
                </div>
              )}

              <button
                type="submit"
                className="flex w-full items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-[#0b8d8a] to-[#0c9d8d] px-4 py-3.5 text-base font-semibold text-white shadow-md shadow-teal-600/20 transition hover:brightness-105 active:scale-[0.99]"
              >
                <span>Sign in</span>
                <ArrowRight className="h-4 w-4" />
              </button>

              <div className="mt-6 text-center text-xs text-slate-500">
                Demo access: any valid email and non-empty password will continue.
              </div>
            </form>

            <div className="mt-8 flex items-center justify-center gap-2 text-xs text-slate-500">
              <ShieldCheck className="h-4 w-4 text-teal-600" />
              Secure clinical access
            </div>
          </div>
        </section>
      </div>
    </div>
  );
};
