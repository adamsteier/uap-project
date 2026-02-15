import { cn, formatLatency } from "@/lib/utils";

interface LatencyBarProps {
  ms: number;
  maxMs?: number;
}

function getLatencyColor(ms: number): string {
  if (ms < 100) return "bg-emerald";
  if (ms < 500) return "bg-cyan";
  if (ms < 1000) return "bg-amber";
  return "bg-rose";
}

export default function LatencyBar({ ms, maxMs = 2000 }: LatencyBarProps) {
  const widthPercent = Math.min((ms / maxMs) * 100, 100);
  const barColor = getLatencyColor(ms);

  return (
    <div className="flex items-center gap-2">
      <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-surface">
        <div
          className={cn("h-full rounded-full transition-all", barColor)}
          style={{ width: `${widthPercent}%` }}
        />
      </div>
      <span className="shrink-0 font-mono text-xs text-text-secondary">
        {formatLatency(ms)}
      </span>
    </div>
  );
}
