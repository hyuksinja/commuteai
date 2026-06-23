import type { LucideIcon } from "lucide-react";

const TONE_CLASSES: Record<string, string> = {
  go: "bg-goDim text-go",
  caution: "bg-cautionDim text-caution",
  danger: "bg-dangerDim text-danger",
  info: "bg-infoDim text-info",
};

export function Badge({
  tone = "info", children, icon: Icon,
}: { tone?: "go" | "caution" | "danger" | "info"; children: React.ReactNode; icon?: LucideIcon }) {
  return (
    <span className={`inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-xs font-medium ${TONE_CLASSES[tone]}`}>
      {Icon && <Icon size={13} />} {children}
    </span>
  );
}
