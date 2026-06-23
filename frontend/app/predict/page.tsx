"use client";

import { useState } from "react";
import { Check, Save, Sparkles } from "lucide-react";
import { BarChart, Bar, Cell, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { TopBar } from "@/components/layout/TopBar";
import { Card } from "@/components/ui/Card";
import { FlapDisplay } from "@/components/ui/FlapDisplay";
import { ModePicker } from "@/components/ui/ModePicker";
import * as api from "@/lib/api";
import { AREAS } from "@/lib/areas";
import type { RecommendationResponse, TransportMode } from "@/lib/types";

const TOOLTIP_STYLE = { background: "#1a2030", border: "1px solid #232a3b", borderRadius: 10, color: "#f4f6fa", fontSize: 12 };

function fmtTime(iso: string) {
  const d = new Date(iso);
  let h = d.getHours(); const m = d.getMinutes(); const ampm = h >= 12 ? "PM" : "AM";
  h = h % 12 || 12;
  return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")} ${ampm}`;
}

function buildChartData(rec: RecommendationResponse) {
  const recTime = rec.recommended_departure;
  const alternatives = rec.alternatives;
  const all = [...alternatives, { departure_time: recTime, arrival_time: rec.expected_arrival, predicted_duration_min: rec.expected_duration_min }];
  return all
    .sort((a, b) => new Date(a.departure_time).getTime() - new Date(b.departure_time).getTime())
    .map(a => ({ label: fmtTime(a.departure_time), duration: Math.round(a.predicted_duration_min), isBest: a.departure_time === recTime }));
}

export default function PredictPage() {
  const [homeId, setHomeId] = useState("koramangala");
  const [officeId, setOfficeId] = useState("whitefield");
  const [mode, setMode] = useState<TransportMode>("car");
  const [arrival, setArrival] = useState("09:00");
  const [result, setResult] = useState<RecommendationResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [saved, setSaved] = useState(false);

  const run = async () => {
    const home = AREAS.find(a => a.id === homeId)!;
    const office = AREAS.find(a => a.id === officeId)!;
    const [h, m] = arrival.split(":").map(Number);
    const desiredArrival = new Date();
    desiredArrival.setHours(h, m, 0, 0);
    if (desiredArrival < new Date()) desiredArrival.setDate(desiredArrival.getDate() + 1);

    setLoading(true);
    setError(null);
    setSaved(false);
    try {
      const rec = await api.getRecommendation({
        desired_arrival_time: desiredArrival.toISOString(),
        origin_lat: home.lat, origin_lng: home.lng,
        destination_lat: office.lat, destination_lng: office.lng,
        transport_mode: mode,
      });
      setResult(rec);
    } catch (e: any) {
      setError(e.message || "Prediction failed — are you signed in?");
    } finally {
      setLoading(false);
    }
  };

  const saveCommute = async () => {
    if (!result) return;
    const home = AREAS.find(a => a.id === homeId)!;
    const office = AREAS.find(a => a.id === officeId)!;
    try {
      await api.saveCommute({
        label: `${home.name} → ${office.name}`,
        origin_address: home.name, origin_lat: home.lat, origin_lng: home.lng,
        destination_address: office.name, destination_lat: office.lat, destination_lng: office.lng,
        transport_mode: mode, desired_arrival_time: arrival + ":00", is_default: true,
      });
      setSaved(true);
    } catch {}
  };

  const chartData = result ? buildChartData(result) : [];

  return (
    <div>
      <TopBar title="Predict" subtitle="Find the exact minute to leave" />
      <div className="px-5 md:px-8 py-6 space-y-6 max-w-5xl">

        {/* Input form */}
        <Card>
          <h3 className="font-semibold mb-4">Plan your commute</h3>
          <div className="grid md:grid-cols-2 gap-4 mb-4">
            <div>
              <label className="text-xs text-muted mb-1.5 block">Home location</label>
              <select value={homeId} onChange={e => setHomeId(e.target.value)}
                className="w-full bg-surface2 border border-edge rounded-lg px-3 py-2.5 text-sm outline-none focus:border-go">
                {AREAS.map(a => <option key={a.id} value={a.id}>{a.name}</option>)}
              </select>
            </div>
            <div>
              <label className="text-xs text-muted mb-1.5 block">Office location</label>
              <select value={officeId} onChange={e => setOfficeId(e.target.value)}
                className="w-full bg-surface2 border border-edge rounded-lg px-3 py-2.5 text-sm outline-none focus:border-go">
                {AREAS.map(a => <option key={a.id} value={a.id}>{a.name}</option>)}
              </select>
            </div>
          </div>
          <div className="mb-4">
            <label className="text-xs text-muted mb-1.5 block">Desired arrival time</label>
            <input type="time" value={arrival} onChange={e => setArrival(e.target.value)}
              className="bg-surface2 border border-edge rounded-lg px-3 py-2.5 text-sm outline-none focus:border-go font-mono" />
          </div>
          <div className="mb-5">
            <label className="text-xs text-muted mb-2 block">Transport mode</label>
            <ModePicker value={mode} onChange={v => setMode(v as TransportMode)} />
          </div>
          {error && <p className="text-danger text-xs bg-dangerDim rounded-lg px-3 py-2 mb-3">{error}</p>}
          <button onClick={run} disabled={loading}
            className="px-5 py-2.5 rounded-xl bg-go text-bg font-semibold flex items-center gap-2 hover:opacity-90 disabled:opacity-60 transition-opacity">
            <Sparkles size={16} /> {loading ? "Predicting…" : "Predict best departure"}
          </button>
        </Card>

        {/* Result */}
        {result && (
          <div className="fade-in space-y-6">
            <Card className="relative overflow-hidden">
              <div className="absolute top-0 left-0 right-0 h-1 signal-line" />
              <div className="flex flex-col md:flex-row md:items-center justify-between gap-6 pt-1">
                <div>
                  <span className="text-xs uppercase tracking-wider text-muted font-mono">Recommended Departure</span>
                  <div className="mt-2">
                    <FlapDisplay value={fmtTime(result.recommended_departure)} size="text-4xl" />
                  </div>
                </div>
                <div className="grid grid-cols-3 gap-3 flex-1 max-w-md">
                  {[
                    ["Travel time", `${Math.round(result.expected_duration_min)}m`, "text-ink"],
                    ["Time saved", `${result.time_saved_min}m`, "text-go"],
                    ["Confidence", `${Math.round(result.confidence_score * 100)}%`, "text-info"],
                  ].map(([label, val, color]) => (
                    <div key={label} className="bg-surface2 rounded-xl p-3 text-center">
                      <p className="text-[11px] text-muted mb-1">{label}</p>
                      <p className={`font-bold font-mono ${color}`}>{val}</p>
                    </div>
                  ))}
                </div>
              </div>
              <div className="flex items-center justify-between mt-5">
                <p className="text-xs text-faint">
                  Arrives ≈ {fmtTime(result.expected_arrival)} · distance {result ? `~${(result.expected_duration_min * 22 / 60).toFixed(1)} km` : ""}
                </p>
                <button onClick={saveCommute}
                  className={`flex items-center gap-1.5 text-xs font-medium px-3 py-1.5 rounded-lg transition-colors ${saved ? "text-go bg-goDim" : "bg-surface2 hover:bg-surface text-muted hover:text-ink"}`}>
                  {saved ? <><Check size={13} /> Saved</> : <><Save size={13} /> Save this commute</>}
                </button>
              </div>
            </Card>

            <div className="grid md:grid-cols-3 gap-6">
              <Card className="md:col-span-2">
                <h3 className="font-semibold mb-4">Travel time by departure window</h3>
                <div className="h-52">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={chartData}>
                      <CartesianGrid stroke="#232a3b" vertical={false} />
                      <XAxis dataKey="label" stroke="#5b6376" fontSize={10} tickLine={false} axisLine={false} />
                      <YAxis stroke="#5b6376" fontSize={11} tickLine={false} axisLine={false} width={28} />
                      <Tooltip contentStyle={TOOLTIP_STYLE} />
                      <Bar dataKey="duration" radius={[6, 6, 0, 0]}>
                        {chartData.map((d, i) => <Cell key={i} fill={d.isBest ? "#2fe08a" : "#3a4258"} />)}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </Card>

              <Card>
                <h3 className="font-semibold mb-4">Alternative windows</h3>
                <div className="space-y-3">
                  {result.alternatives.map((a, i) => (
                    <div key={i} className="flex items-center justify-between bg-surface2 rounded-lg p-3">
                      <div>
                        <p className="text-sm font-medium font-mono">{fmtTime(a.departure_time)}</p>
                        <p className="text-[11px] text-muted">arrives {fmtTime(a.arrival_time)}</p>
                      </div>
                      <span className="text-sm font-mono text-muted">{Math.round(a.predicted_duration_min)}m</span>
                    </div>
                  ))}
                  {result.alternatives.length === 0 && (
                    <p className="text-xs text-muted">No alternatives — this window is already optimal.</p>
                  )}
                </div>
              </Card>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
