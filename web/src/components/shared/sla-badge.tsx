import { cn } from "@/lib/utils";
import { Badge } from "@/components/ui/badge";

interface SLABadgeProps {
  tier: "bronze" | "silver" | "gold" | null;
}

const tierConfig = {
  gold: {
    className: "bg-amber/20 text-amber border-amber/30 hover:bg-amber/30",
    label: "Gold SLA",
  },
  silver: {
    className:
      "bg-slate-400/15 text-slate-300 border-slate-400/30 hover:bg-slate-400/25",
    label: "Silver SLA",
  },
  bronze: {
    className:
      "bg-orange-400/15 text-orange-300 border-orange-400/30 hover:bg-orange-400/25",
    label: "Bronze SLA",
  },
} as const;

export default function SLABadge({ tier }: SLABadgeProps) {
  if (!tier) return null;

  const config = tierConfig[tier];

  return (
    <Badge variant="outline" className={cn("text-xs", config.className)}>
      {config.label}
    </Badge>
  );
}
