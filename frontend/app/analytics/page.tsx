"use client";

import { useEffect, useState } from "react";
import { BarChart, Bar, LineChart, Line, PieChart, Pie, Cell, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from "recharts";
import { TopBar } from "@/components/layout/TopBar";
import { Card } from "@/components/ui/Card";
import * as api from "@/lib/api";
import type { AnalyticsResponse } from "@/lib/types";

const TOOLTIP_STYLE = { background: "#1a2030", border: "1px solid #232a3b", borderRadius: 10, color: "#f4f6fa", fontSize: 12 };
const MODE_COLORS: Record<string, string> = { car: "#5b8cff", bike: "#ffb23e", metro: "#2fe08a", bus: "#ff5470", walk: "#8b94a7", mixed: "#c084fc" };

export default function AnalyticsPage() {
  const [data, setData] = useState<AnalyticsResponse | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    api.getAnalytics(30)
      .then(setData)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const hasData = data && data.total_trips > 0;

  const dailyChart = data?.daily.slice(-14).map(d => ({
    date: new Date(d.period_date).toLocaleDateString("en-IN", { weekday: "short" }),
    optimized: Math.round(d.avg_optimized_duration_min ?? 0),
    naive: Math.round(d.avg_duration_min ?? 0),
    saved: Math.round(d.minutes_saved),
  })) ?? [];

  const modeChart = data?.mode_breakdown.map(m => ({
    name: m.transport_mode, value: m.share_pct, color: MODE_COLORS[m.transport_mode] ?? "#8b94a7",
  })) ?? [];

  return (
    <div>
      <TopBar title="Analytics" subtitle="How much CommuteAI is saving you" />
      <div className="px-5 md:px-8 py-6 space-y-6">

        {/* Stat cards */}
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            ["Time saved (30d)", loading ? "—" : `${((data?.total_minutes_saved ?? 0) / 60).toFixed(1)} hrs`, "text-go"],
            ["Total trips", loading ? "—" : String(data?.total_trips ?? 0), "text-ink"],
            ["Avg commute", loading ? "—" : data?.avg_daily_commute_min ? `${Math.round(data.avg_daily_commute_min)} min` : "—", "text-ink"],
            ["On-time rate", loading ? "—" : data?.on_time_rate ? `${Math.round(data.on_time_rate * 100)}%` : "—", "text-info"],
          ].map(([label, val, color]) => (
            <Card key={label}>
              <p className="text-xs text-muted mb-2">{label}</p>
              <p className={`text-2xl font-bold font-mono ${color}`}>{val}</p>
            </Card>
          ))}
        </div>

        {!hasData && data?.note && (
          <Card>
            <p className="text-sm text-muted leading-relaxed">{data.note}</p>
            <p className="text-xs text-faint mt-3">
              Make a few predictions on the{" "}
              <a href="/predict" className="text-go hover:underline">Predict page</a>
              {" "}and check back after the nightly aggregation job runs.
            </p>
          </Card>
        )}

        {/* Daily bar chart */}
        <Card>
          <div className="flex items-center justify-between mb-4">
            <h3 className="font-semibold">Daily commute — optimised vs naive</h3>
            <div className="flex items-center gap-4 text-xs">
              <span className="flex items-center gap-1.5 text-muted"><span className="w-2.5 h-2.5 rounded-sm bg-surface2 border border-edge inline-block" /> Unoptimised</span>
              <span className="flex items-center gap-1.5 text-go"><span className="w-2.5 h-2.5 rounded-sm bg-go inline-block" /> With CommuteAI</span>
            </div>
          </div>
          <div className="h-56">
            {loading ? (
              <div className="h-full flex items-center justify-center text-muted text-sm">Loading…</div>
            ) : dailyChart.length > 0 ? (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={dailyChart}>
                  <CartesianGrid stroke="#232a3b" vertical={false} />
                  <XAxis dataKey="date" stroke="#5b6376" fontSize={11} tickLine={false} axisLine={false} />
                  <YAxis stroke="#5b6376" fontSize={11} tickLine={false} axisLine={false} width={28} />
                  <Tooltip contentStyle={TOOLTIP_STYLE} />
                  <Bar dataKey="naive" fill="#3a4258" radius={[6, 6, 0, 0]} name="Unoptimised (min)" />
                  <Bar dataKey="optimized" fill="#2fe08a" radius={[6, 6, 0, 0]} name="CommuteAI (min)" />
                </BarChart>
              </ResponsiveContainer>
            ) : (
              <div className="h-full flex items-center justify-center text-muted text-sm">No daily data yet</div>
            )}
          </div>
        </Card>

        {/* Mode breakdown */}
        {modeChart.length > 0 && (
          <Card className="md:w-80">
            <h3 className="font-semibold mb-4">Transport mix</h3>
            <div className="h-40">
              <ResponsiveContainer width="100%" height="100%">
                <PieChart>
                  <Pie data={modeChart} dataKey="value" nameKey="name" innerRadius={40} outerRadius={58} paddingAngle={2}>
                    {modeChart.map((d, i) => <Cell key={i} fill={d.color} />)}
                  </Pie>
                  <Tooltip contentStyle={TOOLTIP_STYLE} formatter={(v: number) => `${v}%`} />
                </PieChart>
              </ResponsiveContainer>
            </div>
            <div className="grid grid-cols-2 gap-1.5 mt-2">
              {modeChart.map(d => (
                <div key={d.name} className="flex items-center gap-1.5 text-xs text-muted">
                  <span className="w-2 h-2 rounded-full" style={{ background: d.color }} />
                  {d.name} {d.value}%
                </div>
              ))}
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}
