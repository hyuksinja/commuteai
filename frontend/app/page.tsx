"use client";

import { ArrowRight, Check, MapPin, Navigation, Sparkles, TrendingUp, Gauge, Bell } from "lucide-react";
import Link from "next/link";
import { useState, useEffect } from "react";
import { Logo } from "@/components/layout/Logo";

const DEMO_SCENARIOS = [
  { dep: "8:18 AM", dur: "42 min", saved: "16 min", conf: "92%" },
  { dep: "7:52 AM", dur: "31 min", saved: "23 min", conf: "95%" },
  { dep: "6:05 PM", dur: "38 min", saved: "19 min", conf: "89%" },
];

function FlapChar({ ch }: { ch: string }) {
  if (ch === " ") return <span className="inline-block" style={{ width: "0.35em" }} />;
  return (
    <span className="inline-flex items-center justify-center font-mono font-semibold relative"
      style={{
        background: "linear-gradient(180deg,#1c2333 0%,#131826 100%)",
        border: "1px solid #2a3146", borderRadius: 6,
        width: "1.05em", height: "1.4em", margin: "0 1px",
        boxShadow: "0 2px 6px rgba(0,0,0,0.35)",
      }}>
      {ch}
      <span className="absolute inset-x-0" style={{ top: "50%", height: 1, background: "rgba(0,0,0,0.45)" }} />
    </span>
  );
}

export default function Landing() {
  const [idx, setIdx] = useState(0);
  useEffect(() => {
    const t = setInterval(() => setIdx(i => (i + 1) % DEMO_SCENARIOS.length), 4000);
    return () => clearInterval(t);
  }, []);
  const s = DEMO_SCENARIOS[idx];

  return (
    <div className="min-h-screen bg-bg text-ink">
      {/* Nav */}
      <nav className="flex items-center justify-between px-6 md:px-12 py-6 max-w-7xl mx-auto">
        <Logo />
        <div className="flex items-center gap-3">
          <Link href="/login" className="text-sm text-muted hover:text-ink transition-colors">Sign in</Link>
          <Link href="/predict" className="px-4 py-2 rounded-lg bg-go text-bg text-sm font-semibold hover:opacity-90 transition-opacity">
            Try it free
          </Link>
        </div>
      </nav>

      {/* Hero */}
      <div className="max-w-7xl mx-auto px-6 md:px-12 pt-12 md:pt-20 pb-20 grid md:grid-cols-2 gap-12 items-center">
        <div>
          <span className="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium bg-infoDim text-info mb-5">
            <MapPin size={13} /> Built for Bengaluru traffic
          </span>
          <h1 className="text-4xl md:text-5xl font-bold leading-tight tracking-tight mt-4">
            Routes tell you <span className="text-faint">how</span>.<br />
            CommuteAI tells you <span className="text-go">when</span>.
          </h1>
          <p className="text-muted text-lg mt-5 max-w-md leading-relaxed">
            Every map app optimizes your route. None of them optimize your departure time.
            CommuteAI forecasts the next two hours of traffic and tells you the exact minute to walk out the door.
          </p>
          <div className="flex items-center gap-3 mt-8">
            <Link href="/predict" className="px-5 py-3 rounded-xl bg-go text-bg font-semibold flex items-center gap-2 hover:opacity-90 transition-opacity">
              Find my departure time <ArrowRight size={16} />
            </Link>
            <Link href="/dashboard" className="px-5 py-3 rounded-xl bg-surface2 border border-edge font-semibold text-sm hover:bg-surface transition-colors">
              Dashboard
            </Link>
          </div>
        </div>

        {/* Live demo card */}
        <div key={idx} className="fade-in">
          <div className="bg-surface border border-edge rounded-3xl p-7 relative overflow-hidden">
            <div className="absolute top-0 left-0 right-0 h-1 signal-line" />
            <div className="flex items-center justify-between mb-5">
              <span className="text-xs uppercase tracking-wider text-muted font-mono">Recommended Departure</span>
              <span className="w-2 h-2 rounded-full bg-go dot-pulse" />
            </div>
            <div className="text-4xl">
              {s.dep.split("").map((ch, i) => <FlapChar key={i} ch={ch} />)}
            </div>
            <div className="grid grid-cols-3 gap-3 mt-7">
              {[["Travel time", s.dur, "text-ink"], ["Time saved", s.saved, "text-go"], ["Confidence", s.conf, "text-info"]].map(([label, val, color]) => (
                <div key={label} className="bg-surface2 rounded-xl p-3">
                  <p className="text-[11px] text-muted mb-1">{label}</p>
                  <p className={`font-semibold font-mono ${color}`}>{val}</p>
                </div>
              ))}
            </div>
            <p className="text-xs text-faint mt-5">Live simulation · Koramangala → Whitefield · refreshes every 4s</p>
          </div>
        </div>
      </div>

      {/* How it works */}
      <div className="max-w-7xl mx-auto px-6 md:px-12 py-16 border-t border-edge">
        <h2 className="text-2xl font-bold mb-10">How it decides your green window</h2>
        <div className="grid md:grid-cols-3 gap-8">
          {[
            { dot: "bg-danger", title: "Tell us your route", body: "Home, office, and the time you need to walk in the door." },
            { dot: "bg-caution", title: "We forecast the road ahead", body: "Historical patterns, day of week, weather, and holidays — modeled minute by minute with XGBoost." },
            { dot: "bg-go", title: "Leave at your green window", body: "One recommended departure time, with the minutes it saves you vs. leaving now." },
          ].map((step, i, arr) => (
            <div key={step.title}>
              <div className="flex items-center gap-3 mb-4">
                <span className={`w-3 h-3 rounded-full ${step.dot}`} />
                {i < arr.length - 1 && <span className="h-px flex-1 bg-edge" />}
              </div>
              <h3 className="font-semibold text-base mb-2">{step.title}</h3>
              <p className="text-sm text-muted leading-relaxed">{step.body}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Feature grid */}
      <div className="max-w-7xl mx-auto px-6 md:px-12 py-16 border-t border-edge grid md:grid-cols-4 gap-6">
        {[
          { icon: Sparkles, title: "Departure recommendation", body: "Best time to leave, expected duration, and a confidence score." },
          { icon: TrendingUp, title: "Traffic forecasting", body: "15, 30, 60 and 120-minute predictions for any Bengaluru route." },
          { icon: Gauge, title: "Live dashboard", body: "Trends, weekly analytics, and monthly time saved — from real data." },
          { icon: Bell, title: "Smart alerts", body: "\"Leave within 10 minutes to save 15 minutes.\" delivered as in-app notifications." },
        ].map(({ icon: Icon, title, body }) => (
          <div key={title}>
            <Icon size={20} className="text-go mb-3" />
            <h4 className="font-semibold mb-1.5 text-sm">{title}</h4>
            <p className="text-sm text-muted leading-relaxed">{body}</p>
          </div>
        ))}
      </div>

      {/* CTA footer */}
      <div className="max-w-7xl mx-auto px-6 md:px-12 py-16 border-t border-edge text-center">
        <h2 className="text-2xl font-bold mb-3">Stop guessing when to leave.</h2>
        <p className="text-muted mb-7">Set your arrival time once. CommuteAI watches the road for you.</p>
        <Link href="/predict" className="px-6 py-3 rounded-xl bg-go text-bg font-semibold hover:opacity-90 transition-opacity inline-block">
          Try the predictor — free
        </Link>
      </div>
      <p className="text-center text-xs text-faint pb-8">CommuteAI · FastAPI + XGBoost + PostgreSQL backend · Next.js frontend</p>
    </div>
  );
}
