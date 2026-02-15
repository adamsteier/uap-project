import Link from "next/link";
import { Star } from "lucide-react";
import { Badge } from "@/components/ui/badge";
import { Card, CardContent, CardHeader } from "@/components/ui/card";
import StatusBadge from "@/components/shared/status-badge";
import SLABadge from "@/components/shared/sla-badge";
import PriceTag from "@/components/shared/price-tag";
import { cn, formatLatency } from "@/lib/utils";
import type { MarketplaceConnector } from "@/lib/types";

interface ConnectorCardProps {
  connector: MarketplaceConnector;
}

export default function ConnectorCard({ connector }: ConnectorCardProps) {
  return (
    <Link href={`/marketplace/${connector.id}`} className="block">
      <Card
        className={cn(
          "bg-elevated border-uap-border transition-all duration-200",
          "hover:border-gateway/40 glow-blue-hover cursor-pointer"
        )}
      >
        <CardHeader className="pb-3">
          <div className="flex items-start justify-between gap-2">
            <div className="min-w-0">
              <h3 className="truncate text-sm font-semibold text-foreground">
                {connector.provider}
              </h3>
              <p className="mt-0.5 truncate text-xs text-text-muted">
                {connector.capability}
              </p>
            </div>
            <Badge
              variant="secondary"
              className="shrink-0 bg-surface text-xs text-text-secondary"
            >
              {connector.category}
            </Badge>
          </div>
        </CardHeader>

        <CardContent className="space-y-3">
          {/* Metrics row */}
          <div className="flex items-center justify-between text-sm">
            <PriceTag price={connector.cost_per_call} />
            <span className="font-mono text-xs text-text-secondary">
              {connector.avg_latency_ms !== null
                ? formatLatency(connector.avg_latency_ms)
                : "N/A"}
            </span>
            {connector.reliability_score !== null && (
              <span className="font-mono text-xs text-emerald">
                {(connector.reliability_score * 100).toFixed(1)}%
              </span>
            )}
          </div>

          {/* Bottom row: status, SLA, rating */}
          <div className="flex items-center justify-between border-t border-uap-border pt-3">
            <div className="flex items-center gap-2">
              <StatusBadge status={connector.health_status} />
              <SLABadge tier={connector.sla_tier} />
            </div>

            {connector.rating_avg !== null && (
              <div className="flex items-center gap-1 text-xs text-text-secondary">
                <Star className="h-3 w-3 fill-amber text-amber" />
                <span className="font-mono">
                  {connector.rating_avg.toFixed(1)}
                </span>
                <span className="text-text-muted">
                  ({connector.rating_count})
                </span>
              </div>
            )}
          </div>
        </CardContent>
      </Card>
    </Link>
  );
}
