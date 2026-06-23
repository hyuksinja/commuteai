"use client";

import { useEffect, useState } from "react";
import { Activity } from "lucide-react";
import { Badge } from "@/components/ui/Badge";
import { useAuth } from "./AuthProvider";

function fmtTime(d: Date) {
  let h = d.getHours();
  const m = d.getMinutes();
  const ampm = h >= 12 ? "PM" : "AM";
  h = h % 12 || 12;
  return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")} ${ampm}`;
}

export function TopBar({ title, subtitle }: { title: string; subtitle?: string }) {
  const [now, setNow] = useState<Date | null>(null);
  const { token, logout } = useAuth();

  useEffect(() => {
    setNow(new Date());
    const t = setInterval(() => setNow(new Date()), 30000);
    return () => clearInterval(t);
  }, []);

  return (
    <div className="flex items-center justify-between px-5 md:px-8 py-5 border-b border-edge">
      <div>
        <h1 className="text-lg font-semibold">{title}</h1>
        {subtitle && <p className="text-sm text-muted mt-0.5">{subtitle}</p>}
      </div>
      <div className="flex items-center gap-3">
        <Badge tone="go" icon={Activity}>Live</Badge>
        {now && <span className="hidden sm:inline text-sm text-muted font-mono">{fmtTime(now)}</span>}
        {token && (
          <button onClick={logout} className="text-xs text-muted hover:text-ink transition-colors">
            Sign out
          </button>
        )}
      </div>
    </div>
  );
}
