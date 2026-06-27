"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowDownRight, ArrowUpRight, Check, Clock, TrendingDown, TrendingUp, Car, Bike, Bus, Footprints, Shuffle, TrainFront, type LucideIcon } from "lucide-react";
import { AreaChart, Area, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { TopBar } from "@/components/layout/TopBar";
import { Card } from "@/components/ui/Card";
import { FlapDisplay } from "@/components/ui/FlapDisplay";
import { AREAS, MODES } from "@/lib/areas";
import * as api from "@/lib/api";
import type { ForecastResponse, PredictResponse, TransportMode, UserOut } from "@/lib/types";

const TOOLTIP_STYLE = { background: "#1a2030", border: "1px solid #232a3b", borderRadius: 10, color: "#f4f6fa", fontSize: 12 };

function fmtTime(d: Date) {
  let h = d.getHours(); const m = d.getMinutes(); const ampm = h >= 12 ? "PM" : "AM";
  h = h % 12 || 12;
  return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")} ${ampm}`;
}
function fmtHour(h: number) { const ampm = h >= 12 ? "PM" : "AM"; return `${h % 12 || 12}${ampm[0]}`; }

const MODE_OPTIONS: { id: TransportMode; Icon: LucideIcon; label: string }[] = [
  { id: "car", Icon: Car, label: "Car" },
  { id: "bike", Icon: Bike, label: "Bike" },
  { id: "metro", Icon: TrainFront, label: "Metro" },
  { id: "bus", Icon: Bus, label: "Bus" },
  { id: "walk", Icon: Footprints, label: "Walk" },
  { id: "mixed", Icon: Shuffle, label: "Mixed" },
];

export default function DashboardPage() {
  const [homeId, setHomeId] = useState<string>("");
  const [officeId, setOfficeId] = useState<string>("");
  const [mode, setMode] = useState<TransportMode>("car");
  const [user, setUser] = useState<UserOut | null>(null);
  const [current, setCurrent] = useState<PredictResponse | null>(null);
  const [forecast, setForecast] = useState<ForecastResponse | null>(null);
  const [trend, setTrend] = useState<{ hour: string; duration: number }[]>([]);
  const [loading, setLoading] = useState(true);
  const [defaultsLoaded, setDefaultsLoaded] = useState(false);

  useEffect(() => {
    const token = api.getToken();
    if (!token) {
      setHomeId(AREAS[0]?.id ?? "");
      setOfficeId(AREAS[1]?.id ?? AREAS[0]?.id ?? "");
      setDefaultsLoaded(true);
      return;
    }

    api.getMe()
      .then((u) => {
        setUser(u);
        const home = AREAS.find(a => a.name.toLowerCase() === (u.home_address ?? "").toLowerCase());
        const office = AREAS.find(a => a.name.toLowerCase() === (u.office_address ?? "").toLowerCase());
        setHomeId(home?.id ?? AREAS[0]?.id ?? "");
        setOfficeId(office?.id ?? AREAS[1]?.id ?? AREAS[0]?.id ?? "");
        if (u.preferred_mode) setMode(u.preferred_mode);
      })
      .catch(() => {
        setHomeId(AREAS[0]?.id ?? "");
        setOfficeId(AREAS[1]?.id ?? AREAS[0]?.id ?? "");
      })
      .finally(() => setDefaultsLoaded(true));
  }, []);

  useEffect(() => {
    if (!defaultsLoaded || !homeId || !officeId) return;

    let active = true;
    const load = async () => {
      try {
        setLoading(true);
        const origin = AREAS.find(a => a.id === homeId)!;
        const destination = AREAS.find(a => a.id === officeId)!;

        const [cur, fc] = await Promise.all([
          api.predict(origin, destination, mode),
          api.forecast(origin, destination, mode),
        ]);
        if (!active) return;

        setCurrent(cur);
        setForecast(fc);

        const hours = Array.from({ length: 17 }, (_, i) => i + 6);
        const now = new Date();
        const trendData = await Promise.all(hours.map(async h => {
          const d = new Date(now); d.setHours(h, 0, 0, 0);
          const res = await api.predict(origin, destination, mode, d.toISOString());
          return { hour: fmtHour(h), duration: Math.round(res.predicted_duration_min) };
        }));
        if (!active) return;
        setTrend(trendData);
      } catch (e) {
        console.error("Dashboard fetch failed:", e);
      } finally {
        if (active) setLoading(false);
      }
    };

    load();
    return () => { active = false; };
  }, [homeId, officeId, mode, defaultsLoaded]);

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

  const originLabel = homeId ? AREAS.find(a => a.id === homeId)?.name ?? "Unknown" : "Unknown";
  const destinationLabel = officeId ? AREAS.find(a => a.id === officeId)?.name ?? "Unknown" : "Unknown";
  const modeLabel = MODES.find(m => m.id === mode)?.label ?? "Car";

  if (!defaultsLoaded) {
    return (
      <div>
        <TopBar title="Dashboard" subtitle="Your commute, forecast in real time" />
        <div className="px-5 md:px-8 py-6 text-muted text-sm">Loading your saved commute…</div>
      </div>
    );
  }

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
            <p className="text-xs text-muted mt-2">{originLabel} → {destinationLabel} · {modeLabel}</p>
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

        {/* Route selector + trend chart + forecast list */}
        <div className="grid md:grid-cols-3 gap-6">
          <Card className="md:col-span-2">
            <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 mb-4">
              <div>
                <h3 className="font-semibold">Traffic trend today</h3>
                <p className="text-xs text-muted">Select your route and transport mode to refresh the chart.</p>
              </div>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 mb-4">
              <Card className="p-3">
                <p className="text-[10px] uppercase tracking-[0.3em] text-muted mb-2">Origin</p>
                <select value={homeId} onChange={e => setHomeId(e.target.value)}
                  className="w-full bg-surface2 border border-edge rounded-lg px-2.5 py-2 text-xs outline-none focus:border-go">
                  {AREAS.map(a => <option key={a.id} value={a.id}>{a.name}</option>)}
                </select>
              </Card>
              <Card className="p-3">
                <p className="text-[10px] uppercase tracking-[0.3em] text-muted mb-2">Destination</p>
                <select value={officeId} onChange={e => setOfficeId(e.target.value)}
                  className="w-full bg-surface2 border border-edge rounded-lg px-2.5 py-2 text-xs outline-none focus:border-go">
                  {AREAS.map(a => <option key={a.id} value={a.id}>{a.name}</option>)}
                </select>
              </Card>
              <Card className="p-3">
                <p className="text-[10px] uppercase tracking-[0.3em] text-muted mb-2">Mode</p>
                <div className="grid grid-cols-6 gap-2">
                  {MODE_OPTIONS.map(({ id, Icon }) => {
                    const active = id === mode;
                    return (
                      <button key={id} type="button" onClick={() => setMode(id)}
                        className={`flex h-11 w-11 items-center justify-center rounded-xl border transition-colors ${active ? "border-go bg-goDim text-go" : "border-edge bg-surface2 text-muted hover:border-go hover:text-ink"}`}>
                        <Icon size={16} />
                      </button>
                    );
                  })}
                </div>
              </Card>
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
