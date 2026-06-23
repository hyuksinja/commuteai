"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { Navigation, Eye, EyeOff } from "lucide-react";
import { useAuth } from "@/components/layout/AuthProvider";

export default function LoginPage() {
  const router = useRouter();
  const { login, register } = useAuth();

  const [tab, setTab] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [showPw, setShowPw] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      if (tab === "login") {
        await login(email, password);
      } else {
        await register({ full_name: name, email, password, default_arrival_time: "09:00:00" });
      }
      router.push("/dashboard");
    } catch (err: any) {
      setError(err.message || "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-bg flex items-center justify-center px-4">
      <div className="w-full max-w-sm">
        {/* Logo */}
        <div className="flex items-center gap-2 justify-center mb-8">
          <div className="w-9 h-9 rounded-xl bg-goDim flex items-center justify-center">
            <Navigation size={18} className="text-go" />
          </div>
          <span className="font-semibold text-lg tracking-tight">
            Commute<span className="text-go">AI</span>
          </span>
        </div>

        <div className="bg-surface border border-edge rounded-2xl p-6">
          {/* Tabs */}
          <div className="flex gap-1 mb-6 bg-surface2 rounded-xl p-1">
            {(["login", "register"] as const).map(t => (
              <button
                key={t}
                onClick={() => { setTab(t); setError(null); }}
                className={`flex-1 py-2 rounded-lg text-sm font-medium transition-colors capitalize ${
                  tab === t ? "bg-surface text-ink shadow-sm" : "text-muted hover:text-ink"
                }`}
              >
                {t === "login" ? "Sign in" : "Create account"}
              </button>
            ))}
          </div>

          <form onSubmit={submit} className="space-y-4">
            {tab === "register" && (
              <div>
                <label className="block text-xs text-muted mb-1.5">Full name</label>
                <input
                  required value={name} onChange={e => setName(e.target.value)}
                  placeholder="Aditi Rao"
                  className="w-full bg-surface2 border border-edge rounded-lg px-3 py-2.5 text-sm outline-none focus:border-go transition-colors"
                />
              </div>
            )}

            <div>
              <label className="block text-xs text-muted mb-1.5">Email</label>
              <input
                required type="email" value={email} onChange={e => setEmail(e.target.value)}
                placeholder="aditi@example.com"
                className="w-full bg-surface2 border border-edge rounded-lg px-3 py-2.5 text-sm outline-none focus:border-go transition-colors"
              />
            </div>

            <div>
              <label className="block text-xs text-muted mb-1.5">Password</label>
              <div className="relative">
                <input
                  required type={showPw ? "text" : "password"}
                  value={password} onChange={e => setPassword(e.target.value)}
                  placeholder={tab === "register" ? "At least 8 characters" : "••••••••"}
                  minLength={8}
                  className="w-full bg-surface2 border border-edge rounded-lg px-3 py-2.5 pr-10 text-sm outline-none focus:border-go transition-colors"
                />
                <button type="button" onClick={() => setShowPw(v => !v)}
                  className="absolute right-3 top-1/2 -translate-y-1/2 text-muted hover:text-ink">
                  {showPw ? <EyeOff size={16} /> : <Eye size={16} />}
                </button>
              </div>
            </div>

            {error && (
              <p className="text-danger text-xs bg-dangerDim rounded-lg px-3 py-2">{error}</p>
            )}

            <button
              type="submit" disabled={loading}
              className="w-full py-2.5 rounded-xl bg-go text-bg font-semibold text-sm hover:opacity-90 disabled:opacity-60 transition-opacity"
            >
              {loading ? "Please wait…" : tab === "login" ? "Sign in" : "Create account"}
            </button>
          </form>

          <p className="text-xs text-center text-muted mt-5">
            {tab === "login" ? "No account? " : "Already have an account? "}
            <button
              onClick={() => { setTab(tab === "login" ? "register" : "login"); setError(null); }}
              className="text-go hover:underline"
            >
              {tab === "login" ? "Create one free" : "Sign in"}
            </button>
          </p>
        </div>
      </div>
    </div>
  );
}
