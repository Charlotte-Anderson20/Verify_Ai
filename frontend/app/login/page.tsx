
"use client";

import Link from "next/link";
import { useState } from "react";
import { useRouter } from "next/navigation";
import {
  ArrowLeft,
  ArrowRight,
  LockKeyhole,
  Mail,
  ShieldCheck,
  Sparkles,
  CheckCircle2,
} from "lucide-react";

import Logo from "@/components/Logo";
import { api, setSession } from "@/lib/api";
import { loginSchema } from "@/lib/validation";

export default function Login() {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const router = useRouter();

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    setError("");

    const parsed = loginSchema.safeParse({ email, password });

    if (!parsed.success) {
      setError(parsed.error.issues[0].message);
      return;
    }

    setBusy(true);

    try {
      const data = await api<any>("/api/auth/login", {
        method: "POST",
        body: JSON.stringify(parsed.data),
      });

      setSession(data.access_token, data.user);
      router.push("/dashboard");
    } catch (err) {
      setError(err instanceof Error ? err.message : "Login failed");
    } finally {
      setBusy(false);
    }
  }

  return (
    <main className="min-h-screen bg-[#f5f7fc] flex items-center justify-center p-4 sm:p-8">

      <div className="w-full max-w-[1100px] grid lg:grid-cols-[0.9fr_1.1fr] bg-white rounded-[28px] overflow-hidden shadow-[0_25px_80px_rgba(30,55,110,0.10)] border border-slate-100 min-h-[680px]">

        {/* LEFT BRAND PANEL */}
        <section className="hidden lg:flex flex-col justify-between relative overflow-hidden bg-gradient-to-br from-[#193c9c] via-[#3158ca] to-[#5275ed] p-12 text-white">

          {/* Decorative backgrounds */}
          <div className="absolute -top-32 -right-32 w-[400px] h-[400px] rounded-full border border-white/10" />
          <div className="absolute -top-20 -right-20 w-[300px] h-[300px] rounded-full border border-white/10" />
          <div className="absolute -bottom-40 -left-32 w-[450px] h-[450px] rounded-full bg-white/[0.05]" />

          <div className="relative z-10">
            <Logo />
          </div>

          <div className="relative z-10 max-w-md">

            <div className="inline-flex items-center gap-2 rounded-full bg-white/10 border border-white/20 px-4 py-2 text-xs font-semibold tracking-wide mb-7">
              <Sparkles size={14} />
              YOUR RESEARCH WORKSPACE
            </div>

            <h2 className="text-[42px] leading-[1.15] font-extrabold tracking-tight mb-6">
              Welcome back.
              <br />
              Let's find the truth.
            </h2>

            <p className="text-blue-100 text-base leading-7 mb-10">
              Continue where you left off. Examine AI-generated claims,
              explore supporting evidence, and make more informed decisions.
            </p>

            <div className="space-y-5">

              {[
                "Continue your verification projects",
                "Access your saved research and sources",
                "Make evidence-backed decisions",
              ].map((item) => (
                <div key={item} className="flex items-center gap-3">
                  <div className="w-6 h-6 rounded-full bg-white/15 flex items-center justify-center shrink-0">
                    <CheckCircle2 size={15} />
                  </div>
                  <span className="text-sm text-blue-50">{item}</span>
                </div>
              ))}

            </div>
          </div>

          <div className="relative z-10 flex items-center justify-between text-xs text-blue-100/70">
            <span>Powered by Codyza</span>
            <span>Evidence first. Always.</span>
          </div>
        </section>

        {/* RIGHT LOGIN PANEL */}
        <section className="flex flex-col justify-center px-6 py-10 sm:px-12 lg:px-14 lg:py-12">

          {/* Mobile logo */}
          <div className="lg:hidden mb-8">
            <Logo />
          </div>

          <div className="w-full max-w-[460px] mx-auto">

            <Link
              href="/"
              className="inline-flex items-center gap-2 text-sm font-medium text-slate-400 hover:text-[#4268db] transition-colors mb-10"
            >
              <ArrowLeft size={16} />
              Back to home
            </Link>

            {/* Heading */}
            <div className="mb-9">

              <div className="inline-flex items-center gap-2 text-[#4268db] text-xs font-bold tracking-widest uppercase mb-4">
                <ShieldCheck size={16} />
                Secure sign in
              </div>

              <h1 className="text-[32px] sm:text-[38px] font-extrabold tracking-tight text-[#172554] leading-tight">
                Welcome back
              </h1>

              <p className="text-[15px] text-slate-500 mt-3 leading-6">
                Sign in to continue to your verification workspace.
                Your evidence-driven research is waiting.
              </p>

            </div>

            {/* Login form */}
            <form onSubmit={submit} className="space-y-6">

              {/* Email */}
              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-2">
                  Email address
                </label>

                <div className="relative group">

                  <Mail
                    size={19}
                    strokeWidth={1.8}
                    className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400 group-focus-within:text-[#4268db] transition-colors pointer-events-none"
                  />

                  <input
                    className="w-full h-[58px] pl-12 pr-4 rounded-xl border border-slate-200 bg-slate-50/70 text-sm text-slate-800 placeholder:text-slate-400 outline-none transition-all focus:bg-white focus:border-[#5275ed] focus:ring-4 focus:ring-blue-500/10 hover:border-slate-300"
                    type="email"
                    autoComplete="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="you@example.com"
                    required
                  />

                </div>
              </div>

              {/* Password */}
              <div>
                <label className="block text-sm font-semibold text-slate-700 mb-2">
                  Password
                </label>

                <div className="relative group">

                  <LockKeyhole
                    size={19}
                    strokeWidth={1.8}
                    className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-400 group-focus-within:text-[#4268db] transition-colors pointer-events-none"
                  />

                  <input
                    className="w-full h-[58px] pl-12 pr-4 rounded-xl border border-slate-200 bg-slate-50/70 text-sm text-slate-800 placeholder:text-slate-400 outline-none transition-all focus:bg-white focus:border-[#5275ed] focus:ring-4 focus:ring-blue-500/10 hover:border-slate-300"
                    type="password"
                    autoComplete="current-password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="Enter your password"
                    required
                  />

                </div>
              </div>

              {/* Error */}
              {error && (
                <p
                  role="alert"
                  className="text-sm text-rose-600 bg-rose-50 border border-rose-100 rounded-xl p-3"
                >
                  {error}
                </p>
              )}

              {/* Submit */}
              <button
                disabled={busy}
                type="submit"
                className="group w-full h-[58px] rounded-xl bg-gradient-to-r from-[#4165d9] to-[#5275ed] hover:from-[#3455c5] hover:to-[#4165d9] text-white text-sm font-bold shadow-lg shadow-blue-500/20 hover:shadow-blue-500/30 transition-all duration-200 flex items-center justify-center gap-3 disabled:opacity-60 disabled:cursor-not-allowed active:scale-[0.99]"
              >
                {busy ? "Signing in..." : "Sign in"}

                {!busy && (
                  <ArrowRight
                    size={18}
                    className="group-hover:translate-x-1 transition-transform"
                  />
                )}
              </button>

            </form>

            {/* Register link */}
            <div className="mt-9 text-center">

              <p className="text-sm text-slate-500">
                New to VerifyAI?{" "}
                <Link
                  href="/register"
                  className="font-bold text-[#4268db] hover:text-[#284bb7] transition-colors"
                >
                  Create an account
                </Link>
              </p>

            </div>

            {/* Mobile footer */}
            <div className="lg:hidden mt-12 text-center">
              <p className="text-xs text-slate-400">
                Powered by Codyza
              </p>
            </div>

          </div>
        </section>

      </div>
    </main>
  );
}
