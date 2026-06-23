import { Navigation } from "lucide-react";
import Link from "next/link";

export function Logo() {
  return (
    <Link href="/" className="flex items-center gap-2 group">
      <div className="w-8 h-8 rounded-lg bg-goDim flex items-center justify-center">
        <Navigation size={16} className="text-go" />
      </div>
      <span className="font-semibold tracking-tight text-[15px]">
        Commute<span className="text-go">AI</span>
      </span>
    </Link>
  );
}
