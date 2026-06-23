export function FlapDisplay({ value, size = "text-2xl" }: { value: string; size?: string }) {
  return (
    <div className={`font-mono ${size} font-semibold tracking-tight flex items-center`}>
      {value.split("").map((ch, i) =>
        ch === " " ? (
          <span key={`gap-${i}`} className="flap-gap" />
        ) : (
          <span key={`${ch}-${i}`} className="flap-tile">{ch}</span>
        )
      )}
    </div>
  );
}
