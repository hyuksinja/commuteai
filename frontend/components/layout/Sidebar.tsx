"use client";

import { BarChart3, LayoutDashboard, MessageSquareText, Settings as SettingsIcon, Sparkles } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { Logo } from "./Logo";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/predict", label: "Predict", icon: Sparkles },
  { href: "/analytics", label: "Analytics", icon: BarChart3 },
  { href: "/assistant", label: "Assistant", icon: MessageSquareText },
  { href: "/settings", label: "Settings", icon: SettingsIcon },
];

export function Sidebar() {
  const pathname = usePathname();
  return (
    <div className="hidden md:flex md:w-60 md:flex-col bg-surface border-r border-edge min-h-screen sticky top-0 px-4 py-5">
      <div className="px-2 mb-8"><Logo /></div>
      <nav className="flex flex-col gap-1">
        {NAV_ITEMS.map((item) => {
          const Icon = item.icon;
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-3 px-3 py-2.5 rounded-xl text-sm font-medium transition-colors ${
                active ? "bg-goDim text-go" : "text-muted hover:text-ink hover:bg-surface2"
              }`}
            >
              <Icon size={17} /> {item.label}
            </Link>
          );
        })}
      </nav>
      <div className="mt-auto px-3 py-4 rounded-xl bg-surface2 border border-edge">
        <p className="text-xs text-muted leading-relaxed">Connected to the live forecast API.</p>
        <div className="flex items-center gap-1.5 mt-2">
          <span className="w-1.5 h-1.5 rounded-full bg-go dot-pulse" />
          <span className="text-[11px] text-go">Live</span>
        </div>
      </div>
    </div>
  );
}
