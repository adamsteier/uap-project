import { cn } from "@/lib/utils";

interface StatusBadgeProps {
  status: "healthy" | "degraded" | "unhealthy";
  checking?: boolean;
}

const statusConfig = {
  healthy: {
    dotColor: "bg-emerald",
    label: "Healthy",
  },
  degraded: {
    dotColor: "bg-amber",
    label: "Degraded",
  },
  unhealthy: {
    dotColor: "bg-rose",
    label: "Unhealthy",
  },
} as const;

export default function StatusBadge({ status, checking }: StatusBadgeProps) {
  const config = statusConfig[status];

  return (
    <span className="inline-flex items-center gap-1.5 text-xs text-text-secondary">
      <span
        className={cn(
          "inline-block h-2 w-2 rounded-full",
          config.dotColor,
          checking && "animate-pulse"
        )}
      />
      <span>{config.label}</span>
    </span>
  );
}
