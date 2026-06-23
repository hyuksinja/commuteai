"use client";

import { Bike, Bus, Car, Footprints, Shuffle, TrainFront, type LucideIcon } from "lucide-react";
import { MODES } from "@/lib/areas";

const ICONS: Record<string, LucideIcon> = {
  car: Car, bike: Bike, metro: TrainFront, bus: Bus, walk: Footprints, mixed: Shuffle,
};

export function ModePicker({ value, onChange }: { value: string; onChange: (mode: string) => void }) {
  return (
    <div className="grid grid-cols-3 sm:grid-cols-6 gap-2">
      {MODES.map((m) => {
        const Icon = ICONS[m.id];
        const active = value === m.id;
        return (
          <button
            key={m.id}
            type="button"
            onClick={() => onChange(m.id)}
            className={`flex flex-col items-center gap-1.5 py-3 rounded-xl border transition-colors ${
              active ? "border-go text-go bg-goDim" : "border-edge text-muted hover:text-ink hover:border-faint"
            }`}
          >
            <Icon size={18} />
            <span className="text-[11px] font-medium">{m.label}</span>
          </button>
        );
      })}
    </div>
  );
}
