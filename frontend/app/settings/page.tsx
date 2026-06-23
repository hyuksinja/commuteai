"use client";

import { useEffect, useState } from "react";
import { Bell, Check, MapPin, User } from "lucide-react";
import { TopBar } from "@/components/layout/TopBar";
import { Card } from "@/components/ui/Card";
import { Toggle } from "@/components/ui/Toggle";
import { ModePicker } from "@/components/ui/ModePicker";
import { AREAS } from "@/lib/areas";
import * as api from "@/lib/api";
import type { TransportMode, UserOut, HistoryResponse } from "@/lib/types";

export default function SettingsPage() {
  const [user, setUser] = useState<UserOut | null>(null);
  const [history, setHistory] = useState<HistoryResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);

  // Local form state
  const [homeAddr, setHomeAddr] = useState("Koramangala");
  const [officeAddr, setOfficeAddr] = useState("Whitefield");
  const [mode, setMode] = useState<TransportMode>("car");
  const [arrivalTime, setArrivalTime] = useState("09:00");
  const [units, setUnits] = useState<"km" | "mi">("km");
  const [notifDep, setNotifDep] = useState(true);
  const [notifSurge, setNotifSurge] = useState(true);
  const [notifWeekly, setNotifWeekly] = useState(false);

  useEffect(() => {
    Promise.all([api.getMe(), api.getHistory(5)])
      .then(([u, h]) => {
        setUser(u);
        setHistory(h);
        setHomeAddr(u.home_address ?? "Koramangala");
        setOfficeAddr(u.office_address ?? "Whitefield");
        setMode(u.preferred_mode as TransportMode);
        setArrivalTime(u.default_arrival_time.slice(0, 5));
        setUnits(u.units as "km" | "mi");
        setNotifDep(u.notif_departure);
        setNotifSurge(u.notif_surge);
        setNotifWeekly(u.notif_weekly);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const save = async () => {
    setSaving(true);
    try {
      const updated = await api.updateMe({
        home_address: homeAddr,
        office_address: officeAddr,
        preferred_mode: mode,
        default_arrival_time: arrivalTime + ":00",
        units,
        notif_departure: notifDep,
        notif_surge: notifSurge,
        notif_weekly: notifWeekly,
      });
      setUser(updated);
      setSaved(true);
      setTimeout(() => setSaved(false), 2500);
    } catch {}
    finally { setSaving(false); }
  };

  if (loading) {
    return (
      <div>
        <TopBar title="Settings" />
        <div className="px-5 md:px-8 py-6 text-muted text-sm">Loading your profile…</div>
      </div>
    );
  }

  return (
    <div>
      <TopBar title="Settings" subtitle="Defaults, alerts, and commute preferences" />
      <div className="px-5 md:px-8 py-6 space-y-6 max-w-3xl">

        {/* Profile */}
        <Card>
          <h3 className="font-semibold mb-4 flex items-center gap-2"><User size={16} /> Profile</h3>
          <div className="grid md:grid-cols-2 gap-4">
            <div>
              <label className="text-xs text-muted mb-1.5 block">Name</label>
              <input defaultValue={user?.full_name} readOnly
                className="w-full bg-surface2 border border-edge rounded-lg px-3 py-2.5 text-sm text-muted cursor-not-allowed" />
            </div>
            <div>
              <label className="text-xs text-muted mb-1.5 block">Email</label>
              <input defaultValue={user?.email} readOnly
                className="w-full bg-surface2 border border-edge rounded-lg px-3 py-2.5 text-sm text-muted cursor-not-allowed" />
            </div>
          </div>
        </Card>

        {/* Default commute */}
        <Card>
          <h3 className="font-semibold mb-4 flex items-center gap-2"><MapPin size={16} /> Default commute</h3>
          <div className="grid md:grid-cols-2 gap-4 mb-4">
            <div>
              <label className="text-xs text-muted mb-1.5 block">Home location</label>
              <select value={homeAddr} onChange={e => setHomeAddr(e.target.value)}
                className="w-full bg-surface2 border border-edge rounded-lg px-3 py-2.5 text-sm outline-none focus:border-go">
                {AREAS.map(a => <option key={a.id} value={a.name}>{a.name}</option>)}
              </select>
            </div>
            <div>
              <label className="text-xs text-muted mb-1.5 block">Office location</label>
              <select value={officeAddr} onChange={e => setOfficeAddr(e.target.value)}
                className="w-full bg-surface2 border border-edge rounded-lg px-3 py-2.5 text-sm outline-none focus:border-go">
                {AREAS.map(a => <option key={a.id} value={a.name}>{a.name}</option>)}
              </select>
            </div>
          </div>
          <div className="mb-4">
            <label className="text-xs text-muted mb-1.5 block">Default arrival time</label>
            <input type="time" value={arrivalTime} onChange={e => setArrivalTime(e.target.value)}
              className="bg-surface2 border border-edge rounded-lg px-3 py-2.5 text-sm outline-none focus:border-go font-mono" />
          </div>
          <div>
            <label className="text-xs text-muted mb-2 block">Default transport mode</label>
            <ModePicker value={mode} onChange={v => setMode(v as TransportMode)} />
          </div>
        </Card>

        {/* Notifications */}
        <Card>
          <h3 className="font-semibold mb-4 flex items-center gap-2"><Bell size={16} /> Notifications</h3>
          <div className="space-y-4">
            {[
              ["Departure alerts", "Notify me when my optimal window opens", notifDep, setNotifDep],
              ["Traffic surge alerts", "Notify me when traffic is about to spike", notifSurge, setNotifSurge],
              ["Weekly summary", "Email a recap of time saved each week", notifWeekly, setNotifWeekly],
            ].map(([label, desc, val, set]) => (
              <div key={label as string} className="flex items-center justify-between">
                <div>
                  <p className="text-sm font-medium">{label as string}</p>
                  <p className="text-xs text-muted">{desc as string}</p>
                </div>
                <Toggle checked={val as boolean} onChange={set as (v: boolean) => void} />
              </div>
            ))}
          </div>
        </Card>

        {/* Units */}
        <Card>
          <h3 className="font-semibold mb-4">Distance units</h3>
          <div className="flex gap-2">
            {(["km", "mi"] as const).map(u => (
              <button key={u} onClick={() => setUnits(u)}
                className={`px-4 py-2 rounded-lg text-sm font-medium border transition-colors ${units === u ? "border-go text-go bg-goDim" : "border-edge text-muted hover:text-ink"}`}>
                {u}
              </button>
            ))}
          </div>
        </Card>

        <button onClick={save} disabled={saving}
          className={`px-5 py-2.5 rounded-xl font-semibold flex items-center gap-2 transition-colors disabled:opacity-60 ${saved ? "bg-goDim text-go" : "bg-go text-bg hover:opacity-90"}`}>
          {saved ? <><Check size={16} /> Saved to your profile</> : saving ? "Saving…" : "Save changes"}
        </button>

        {/* Recent predictions */}
        {history && history.items.length > 0 && (
          <Card>
            <h3 className="font-semibold mb-4">Recent predictions</h3>
            <div className="divide-y divide-edge">
              {history.items.map(item => (
                <div key={item.id} className="flex items-center justify-between py-3">
                  <div>
                    <p className="text-sm font-mono">
                      {new Date(item.requested_departure).toLocaleString("en-IN", { dateStyle: "short", timeStyle: "short" })}
                    </p>
                    <p className="text-xs text-muted">Model {item.model_version}</p>
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-semibold font-mono">{Math.round(item.predicted_duration_min)} min</p>
                    {item.confidence_score && (
                      <p className="text-xs text-muted">{Math.round(item.confidence_score * 100)}% conf</p>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </Card>
        )}
      </div>
    </div>
  );
}
