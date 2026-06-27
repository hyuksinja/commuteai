"use client";

import { BarChart3, LayoutDashboard, MessageSquareText, Settings as SettingsIcon, Sparkles } from "lucide-react";
import Link from "next/link";
import { usePathname } from "next/navigation";

const NAV_ITEMS = [
  { href: "/dashboard", label: "Dashboard", icon: LayoutDashboard },
  { href: "/predict", label: "Predict", icon: Sparkles },
  { href: "/analytics", label: "Analytics", icon: BarChart3 },
  { href: "/assistant", label: "Ask", icon: MessageSquareText },
  { href: "/settings", label: "Settings", icon: SettingsIcon },
];

export function MobileTabBar() {
  const pathname = usePathname();
  return (
    <div className="md:hidden fixed bottom-0 inset-x-0 bg-surface border-t border-edge flex justify-around py-2 z-30">
      {NAV_ITEMS.map((item) => {
        const Icon = item.icon;
        const active = pathname === item.href;
        return (
          <Link key={item.href} href={item.href} className={`flex flex-col items-center gap-1 px-3 py-1 ${active ? "text-go" : "text-faint"}`}>
            <Icon size={19} />
            <span className="text-[10px] font-medium">{item.label}</span>
          </Link>
        );
      })}
    </div>
  );
}
