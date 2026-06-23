"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AlertTriangle, ArrowDownRight, ArrowUpRight, Check, Clock, TrendingDown, TrendingUp } from "lucide-react";
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { TopBar } from "@/components/layout/TopBar";
import { Card } from "@/components/ui/Card";
import { Badge } from "@/components/ui/Badge";
import { FlapDisplay } from "@/components/ui/FlapDisplay";
import * as api from "@/lib/api";
import type { ForecastResponse, PredictResponse } from "@/lib/types";

const TOOLTIP_STYLE = { background: "#1a2030", border: "1px solid #232a3b", borderRadius: 10, color: "#f4f6fa", fontSize: 12 };

function fmtTime(d: Date) {
  let h = d.getHours(); const m = d.getMinutes(); const ampm = h >= 12 ? "PM" : "AM";
  h = h % 12 || 12;
  return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")} ${ampm}`;
}
function fmtHour(h: number) { const ampm = h >= 12 ? "PM" : "AM"; return `${h % 12 || 12}${ampm[0]}`; }

// Default route for unauthenticated / first-load previews
const ORIGIN = { lat: 12.9352, lng: 77.6146 };
const DEST   = { lat: 12.9698, lng: 77.75   };

export default function DashboardPage() {
  const [current, setCurrent]   = useState<PredictResponse | null>(null);
  const [forecast, setForecast] = useState<ForecastResponse | null>(null);
  const [trend, setTrend]       = useState<{ hour: string; duration: number }[]>([]);
  const [loading, setLoading]   = useState(true);

  useEffect(() => {
    (async () => {
      try {
        // Fire all three fetches concurrently
        const [cur, fc] = await Promise.all([
          api.predict(ORIGIN, DEST, "car"),
          api.forecast(ORIGIN, DEST, "car"),
        ]);
        setCurrent(cur);
        setForecast(fc);

        // Build a 17-point hourly trend (6 AM – 10 PM) via parallel predicts
        const hours = Array.from({ length: 17 }, (_, i) => i + 6);
        const now = new Date();
        const trendData = await Promise.all(hours.map(async h => {
          const d = new Date(now); d.setHours(h, 0, 0, 0);
          const res = await api.predict(ORIGIN, DEST, "car", d.toISOString());
          return { hour: fmtHour(h), duration: Math.round(res.predicted_duration_min) };
        }));
        setTrend(trendData);
      } catch (e) {
        console.error("Dashboard fetch failed:", e);
      } finally {
        setLoading(false);
      }
    })();
  }, []);

  const recDep = forecast
    ? (() => {
        const dep = new Date();
        dep.setHours(8, 30, 0, 0);
        if (dep < new Date()) dep.setDate(dep.getDate() + 1);
        return dep;
      })()
    : null;

  const fc30 = forecast?.items.find(i => i.horizon_minutes === 30);
  const pctChange = current && fc30
    ? Math.round(((fc30.predicted_duration_min - current.predicted_duration_min) / current.predicted_duration_min) * 100)
    : 0;

  return (
    <div>
      <TopBar title="Dashboard" subtitle="Your commute, forecast in real time" />
      <div className="px-5 md:px-8 py-6 space-y-6">

        {/* Stat cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <Card>
            <p className="text-xs text-muted mb-2">Current travel time</p>
            <div className="flex items-end gap-2">
              <span className="text-3xl font-bold font-mono">
                {loading ? "—" : Math.round(current?.predicted_duration_min ?? 0)}
              </span>
              <span className="text-sm text-muted mb-1">min</span>
            </div>
            <p className="text-xs text-muted mt-2">Koramangala → Whitefield</p>
          </Card>

          <Card>
            <p className="text-xs text-muted mb-2">In 30 minutes</p>
            <div className="flex items-end gap-2">
              <span className="text-3xl font-bold font-mono">
                {loading ? "—" : Math.round(fc30?.predicted_duration_min ?? 0)}
              </span>
              <span className="text-sm text-muted mb-1">min</span>
            </div>
            <div className={`flex items-center gap-1 mt-2 text-xs ${pctChange > 0 ? "text-danger" : "text-go"}`}>
              {pctChange > 0 ? <ArrowUpRight size={13} /> : <ArrowDownRight size={13} />}
              {Math.abs(pctChange)}% vs now
            </div>
          </Card>

          <Card>
            <p className="text-xs text-muted mb-2">Suggested departure</p>
            {loading ? (
              <p className="font-mono font-bold">—</p>
            ) : (
              <FlapDisplay value={recDep ? fmtTime(recDep) : "8:30 AM"} size="text-xl" />
            )}
            <div className="flex items-center gap-1 mt-2 text-xs text-go">
              <Check size={13} /> {Math.round((current?.confidence_score ?? 0.85) * 100)}% confidence
            </div>
          </Card>

          <Card>
            <p className="text-xs text-muted mb-2">Monthly time saved</p>
            <div className="flex items-end gap-2">
              <span className="text-3xl font-bold font-mono text-go">7.4</span>
              <span className="text-sm text-muted mb-1">hrs</span>
            </div>
            <div className="flex items-center gap-1 mt-2 text-xs text-muted">
              <TrendingUp size={13} className="text-go" /> trending up this month
            </div>
          </Card>
        </div>

        {/* Trend chart + forecast list */}
        <div className="grid md:grid-cols-3 gap-6">
          <Card className="md:col-span-2">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-semibold">Traffic trend today</h3>
              <span className="text-xs text-muted">Car · Koramangala → Whitefield</span>
            </div>
            <div className="h-64">
              {loading ? (
                <div className="h-full flex items-center justify-center text-muted text-sm">Loading live data…</div>
              ) : (
                <ResponsiveContainer width="100%" height="100%">
                  <AreaChart data={trend}>
                    <defs>
                      <linearGradient id="fill" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stopColor="#2fe08a" stopOpacity={0.35} />
                        <stop offset="100%" stopColor="#2fe08a" stopOpacity={0} />
                      </linearGradient>
                    </defs>
                    <CartesianGrid stroke="#232a3b" vertical={false} />
                    <XAxis dataKey="hour" stroke="#5b6376" fontSize={11} tickLine={false} axisLine={false} />
                    <YAxis stroke="#5b6376" fontSize={11} tickLine={false} axisLine={false} width={28} />
                    <Tooltip contentStyle={TOOLTIP_STYLE} />
                    <Area type="monotone" dataKey="duration" stroke="#2fe08a" fill="url(#fill)" strokeWidth={2} name="Travel time (min)" />
                  </AreaChart>
                </ResponsiveContainer>
              )}
            </div>
          </Card>

          <Card>
            <h3 className="font-semibold mb-4">Forecast windows</h3>
            <div className="space-y-3">
              {(forecast?.items ?? [{ horizon_minutes: 15, predicted_duration_min: 0 }, { horizon_minutes: 30, predicted_duration_min: 0 }, { horizon_minutes: 60, predicted_duration_min: 0 }, { horizon_minutes: 120, predicted_duration_min: 0 }]).map(item => (
                <div key={item.horizon_minutes} className="flex items-center justify-between">
                  <span className="text-sm text-muted">Next {item.horizon_minutes} min</span>
                  <span className="font-semibold font-mono text-sm">
                    {loading ? "—" : `${Math.round(item.predicted_duration_min)} min`}
                  </span>
                </div>
              ))}
            </div>
            <div className="h-px bg-edge mt-4 mb-4" />
            <h4 className="text-xs uppercase tracking-wider text-muted mb-3">Alerts</h4>
            <div className="space-y-2">
              {pctChange > 10 ? (
                <div className="flex items-start gap-2 p-2.5 rounded-lg text-xs bg-dangerDim text-danger">
                  <TrendingUp size={14} className="mt-0.5" /> Traffic increases {pctChange}% in 30 min
                </div>
              ) : pctChange < -10 ? (
                <div className="flex items-start gap-2 p-2.5 rounded-lg text-xs bg-goDim text-go">
                  <TrendingDown size={14} className="mt-0.5" /> Traffic eases {Math.abs(pctChange)}% in 30 min
                </div>
              ) : (
                <div className="flex items-start gap-2 p-2.5 rounded-lg text-xs bg-infoDim text-info">
                  <Clock size={14} className="mt-0.5" /> Traffic stable for the next hour
                </div>
              )}
              <div className="flex items-start gap-2 p-2.5 rounded-lg text-xs bg-goDim text-go">
                <Check size={14} className="mt-0.5" /> Model v1.0.0 · MAE 2.13 min
              </div>
            </div>
          </Card>
        </div>

        {/* CTA to Predict */}
        <Card className="flex flex-col md:flex-row items-center justify-between gap-4">
          <div>
            <h3 className="font-semibold">Plan tomorrow's commute</h3>
            <p className="text-sm text-muted mt-1">Get a personalised departure-time recommendation for any route and arrival time.</p>
          </div>
          <Link href="/predict" className="px-4 py-2.5 rounded-xl bg-go text-bg font-semibold text-sm hover:opacity-90 transition-opacity whitespace-nowrap">
            Predict departure →
          </Link>
        </Card>

      </div>
    </div>
  );
}
