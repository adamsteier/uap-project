import { cn, formatLatency } from "@/lib/utils";
import type { ConnectorBenchmarks } from "@/lib/types";

interface BenchmarkChartProps {
  benchmarks: ConnectorBenchmarks;
}

function latencyColor(ms: number): string {
  if (ms < 100) return "bg-emerald";
  if (ms < 500) return "bg-cyan";
  if (ms < 1000) return "bg-amber";
  return "bg-rose";
}

interface BenchmarkRowProps {
  label: string;
  value: string;
  barPercent: number;
  barColor: string;
}

function BenchmarkRow({ label, value, barPercent, barColor }: BenchmarkRowProps) {
  return (
    <div className="flex items-center gap-3">
      <span className="w-28 shrink-0 text-xs text-text-secondary">{label}</span>
      <div className="h-2 flex-1 overflow-hidden rounded-full bg-surface">
        <div
          className={cn("h-full rounded-full transition-all duration-500", barColor)}
          style={{ width: `${Math.max(barPercent, 1)}%` }}
        />
      </div>
      <span className="w-20 shrink-0 text-right font-mono text-xs text-foreground">
        {value}
      </span>
    </div>
  );
}

export default function BenchmarkChart({ benchmarks }: BenchmarkChartProps) {
  const maxLatency = 2000;

  const rows = [
    {
      label: "Avg Latency",
      value: formatLatency(benchmarks.avg_latency_ms),
      barPercent: Math.min((benchmarks.avg_latency_ms / maxLatency) * 100, 100),
      barColor: latencyColor(benchmarks.avg_latency_ms),
    },
    {
      label: "P95 Latency",
      value: formatLatency(benchmarks.p95_latency_ms),
      barPercent: Math.min((benchmarks.p95_latency_ms / maxLatency) * 100, 100),
      barColor: latencyColor(benchmarks.p95_latency_ms),
    },
    {
      label: "P99 Latency",
      value: formatLatency(benchmarks.p99_latency_ms),
      barPercent: Math.min((benchmarks.p99_latency_ms / maxLatency) * 100, 100),
      barColor: latencyColor(benchmarks.p99_latency_ms),
    },
    {
      label: "Uptime (30d)",
      value: `${benchmarks.uptime_30d.toFixed(2)}%`,
      barPercent: benchmarks.uptime_30d,
      barColor: "bg-emerald",
    },
    {
      label: "Error Rate (7d)",
      value: `${benchmarks.error_rate_7d.toFixed(2)}%`,
      barPercent: Math.min(benchmarks.error_rate_7d * 10, 100), // Scale: 10% fills bar
      barColor: "bg-rose",
    },
  ];

  return (
    <div className="space-y-3">
      <h3 className="text-sm font-semibold text-foreground">
        Performance Benchmarks
      </h3>
      <div className="space-y-2.5 rounded-lg border border-uap-border bg-elevated p-4">
        {rows.map((row) => (
          <BenchmarkRow
            key={row.label}
            label={row.label}
            value={row.value}
            barPercent={row.barPercent}
            barColor={row.barColor}
          />
        ))}
      </div>
      {benchmarks.total_requests_30d > 0 && (
        <p className="text-xs text-text-muted">
          Based on{" "}
          <span className="font-mono text-text-secondary">
            {benchmarks.total_requests_30d.toLocaleString()}
          </span>{" "}
          requests in the last 30 days
        </p>
      )}
    </div>
  );
}
