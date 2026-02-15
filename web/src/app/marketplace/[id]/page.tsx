"use client";

import { useCallback, useEffect, useState } from "react";
import { useParams, useRouter } from "next/navigation";
import Link from "next/link";
import {
  ArrowLeft,
  Star,
  Shield,
  Activity,
  Clock,
  Send,
} from "lucide-react";
import { apiClient } from "@/lib/api";
import { useAuth } from "@/lib/auth";
import { cn, formatPrice, formatLatency } from "@/lib/utils";
import type {
  MarketplaceConnector,
  MarketplaceListResponse,
  ConnectorBenchmarks,
  ConnectorSLA,
  RatingSubmit,
} from "@/lib/types";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import StatusBadge from "@/components/shared/status-badge";
import SLABadge from "@/components/shared/sla-badge";
import PriceTag from "@/components/shared/price-tag";
import LatencyBar from "@/components/shared/latency-bar";
import BenchmarkChart from "@/components/marketplace/benchmark-chart";

export default function ConnectorDetailPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const { isAuthenticated } = useAuth();

  const [connector, setConnector] = useState<MarketplaceConnector | null>(null);
  const [benchmarks, setBenchmarks] = useState<ConnectorBenchmarks | null>(
    null
  );
  const [sla, setSla] = useState<ConnectorSLA | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Rating form state
  const [ratingScore, setRatingScore] = useState("5");
  const [ratingComment, setRatingComment] = useState("");
  const [isSubmittingRating, setIsSubmittingRating] = useState(false);
  const [ratingSuccess, setRatingSuccess] = useState(false);
  const [ratingError, setRatingError] = useState<string | null>(null);

  const fetchConnector = useCallback(async () => {
    if (!params.id) return;

    setIsLoading(true);
    setError(null);

    try {
      // Fetch connector details
      const data = await apiClient.get<MarketplaceListResponse>(
        "/api/marketplace",
        { connector_id: params.id }
      );

      const found = data.connectors.find((c) => c.id === params.id);
      if (!found) {
        setError("Connector not found");
        return;
      }
      setConnector(found);

      // Fetch benchmarks (best effort)
      try {
        const bench = await apiClient.get<ConnectorBenchmarks>(
          `/api/marketplace/connectors/${params.id}/benchmarks`
        );
        setBenchmarks(bench);
      } catch {
        // Benchmarks may not be available
      }

      // Fetch SLA (best effort)
      try {
        const slaData = await apiClient.get<ConnectorSLA>(
          `/api/marketplace/connectors/${params.id}/sla`
        );
        setSla(slaData);
      } catch {
        // SLA may not be available
      }
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to load connector"
      );
    } finally {
      setIsLoading(false);
    }
  }, [params.id]);

  useEffect(() => {
    fetchConnector();
  }, [fetchConnector]);

  const handleSubmitRating = async () => {
    if (!params.id) return;

    setIsSubmittingRating(true);
    setRatingError(null);
    setRatingSuccess(false);

    try {
      const body: RatingSubmit = {
        score: parseInt(ratingScore, 10),
        ...(ratingComment.trim() ? { comment: ratingComment.trim() } : {}),
      };

      await apiClient.post(
        `/api/marketplace/connectors/${params.id}/ratings`,
        body
      );

      setRatingSuccess(true);
      setRatingComment("");
      // Refetch to get updated rating
      fetchConnector();
    } catch (err) {
      setRatingError(
        err instanceof Error ? err.message : "Failed to submit rating"
      );
    } finally {
      setIsSubmittingRating(false);
    }
  };

  // Loading skeleton
  if (isLoading) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6 lg:px-8">
        <div className="mb-6 h-5 w-32 animate-pulse rounded bg-surface" />
        <div className="space-y-6">
          <div className="h-8 w-64 animate-pulse rounded bg-surface" />
          <div className="h-4 w-48 animate-pulse rounded bg-surface" />
          <div className="grid gap-4 sm:grid-cols-3">
            {Array.from({ length: 3 }).map((_, i) => (
              <div
                key={i}
                className="h-24 animate-pulse rounded-lg border border-uap-border bg-elevated"
              />
            ))}
          </div>
          <div className="h-48 animate-pulse rounded-lg border border-uap-border bg-elevated" />
        </div>
      </div>
    );
  }

  // Error state
  if (error || !connector) {
    return (
      <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6 lg:px-8">
        <Link
          href="/marketplace"
          className="mb-6 inline-flex items-center gap-1 text-sm text-text-secondary hover:text-foreground transition-colors"
        >
          <ArrowLeft className="h-4 w-4" />
          Back to Marketplace
        </Link>
        <div className="flex flex-col items-center justify-center py-20 text-center">
          <p className="text-rose mb-4">{error || "Connector not found"}</p>
          <Button
            variant="outline"
            onClick={() => router.push("/marketplace")}
            className="border-uap-border"
          >
            Return to Marketplace
          </Button>
        </div>
      </div>
    );
  }

  return (
    <div className="mx-auto max-w-4xl px-4 py-10 sm:px-6 lg:px-8">
      {/* Back link */}
      <Link
        href="/marketplace"
        className="mb-6 inline-flex items-center gap-1 text-sm text-text-secondary hover:text-foreground transition-colors"
      >
        <ArrowLeft className="h-4 w-4" />
        Back to Marketplace
      </Link>

      {/* Header */}
      <div className="mb-8">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
          <div>
            <h1 className="text-2xl font-bold text-foreground sm:text-3xl">
              {connector.provider}
            </h1>
            <p className="mt-1 text-text-secondary">{connector.capability}</p>
          </div>
          <div className="flex items-center gap-2">
            <Badge
              variant="secondary"
              className="bg-surface text-text-secondary"
            >
              {connector.category}
            </Badge>
            <Badge variant="outline" className="font-mono text-xs">
              v{connector.version}
            </Badge>
          </div>
        </div>

        <div className="mt-4 flex flex-wrap items-center gap-3">
          <StatusBadge status={connector.health_status} />
          <SLABadge tier={connector.sla_tier} />
          <Badge variant="outline" className="font-mono text-xs text-text-muted">
            {connector.latency_class}
          </Badge>
        </div>
      </div>

      <Separator className="mb-8 bg-uap-border" />

      {/* Key metrics cards */}
      <div className="mb-8 grid gap-4 sm:grid-cols-3">
        {/* Price */}
        <div className="rounded-lg border border-uap-border bg-elevated p-4">
          <div className="mb-1 flex items-center gap-1.5 text-xs text-text-muted">
            <Clock className="h-3.5 w-3.5" />
            Cost per Call
          </div>
          <div className="text-lg">
            <PriceTag price={connector.cost_per_call} />
          </div>
        </div>

        {/* Latency */}
        <div className="rounded-lg border border-uap-border bg-elevated p-4">
          <div className="mb-1 flex items-center gap-1.5 text-xs text-text-muted">
            <Activity className="h-3.5 w-3.5" />
            Avg Latency
          </div>
          {connector.avg_latency_ms !== null ? (
            <LatencyBar ms={connector.avg_latency_ms} />
          ) : (
            <span className="text-sm text-text-muted">N/A</span>
          )}
        </div>

        {/* Reliability */}
        <div className="rounded-lg border border-uap-border bg-elevated p-4">
          <div className="mb-1 flex items-center gap-1.5 text-xs text-text-muted">
            <Shield className="h-3.5 w-3.5" />
            Reliability
          </div>
          {connector.reliability_score !== null ? (
            <span className="font-mono text-lg text-emerald">
              {(connector.reliability_score * 100).toFixed(1)}%
            </span>
          ) : (
            <span className="text-sm text-text-muted">N/A</span>
          )}
        </div>
      </div>

      {/* Additional metrics row */}
      {(connector.p95_latency_ms !== null ||
        connector.uptime_30d !== null ||
        connector.error_rate_7d !== null) && (
        <div className="mb-8 rounded-lg border border-uap-border bg-elevated p-4">
          <h3 className="mb-3 text-sm font-semibold text-foreground">
            Additional Metrics
          </h3>
          <div className="grid gap-4 sm:grid-cols-3">
            {connector.p95_latency_ms !== null && (
              <div>
                <span className="text-xs text-text-muted">P95 Latency</span>
                <p className="font-mono text-sm text-foreground">
                  {formatLatency(connector.p95_latency_ms)}
                </p>
              </div>
            )}
            {connector.uptime_30d !== null && (
              <div>
                <span className="text-xs text-text-muted">Uptime (30d)</span>
                <p className="font-mono text-sm text-emerald">
                  {connector.uptime_30d.toFixed(2)}%
                </p>
              </div>
            )}
            {connector.error_rate_7d !== null && (
              <div>
                <span className="text-xs text-text-muted">Error Rate (7d)</span>
                <p
                  className={cn(
                    "font-mono text-sm",
                    connector.error_rate_7d > 1
                      ? "text-rose"
                      : "text-foreground"
                  )}
                >
                  {connector.error_rate_7d.toFixed(2)}%
                </p>
              </div>
            )}
          </div>
        </div>
      )}

      {/* Benchmark chart */}
      {benchmarks && (
        <div className="mb-8">
          <BenchmarkChart benchmarks={benchmarks} />
        </div>
      )}

      {/* SLA section */}
      {sla && (
        <div className="mb-8">
          <h3 className="mb-3 text-sm font-semibold text-foreground">
            SLA Guarantees
          </h3>
          <div className="overflow-hidden rounded-lg border border-uap-border bg-elevated">
            <table className="w-full text-sm">
              <thead>
                <tr className="border-b border-uap-border text-left">
                  <th className="px-4 py-3 text-xs font-medium text-text-muted">
                    Guarantee
                  </th>
                  <th className="px-4 py-3 text-right text-xs font-medium text-text-muted">
                    Value
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-uap-border">
                <tr>
                  <td className="px-4 py-3 text-text-secondary">
                    Uptime Guarantee
                  </td>
                  <td className="px-4 py-3 text-right font-mono text-emerald">
                    {sla.uptime_guarantee.toFixed(2)}%
                  </td>
                </tr>
                <tr>
                  <td className="px-4 py-3 text-text-secondary">
                    Max Latency
                  </td>
                  <td className="px-4 py-3 text-right font-mono text-foreground">
                    {formatLatency(sla.max_latency_ms)}
                  </td>
                </tr>
                <tr>
                  <td className="px-4 py-3 text-text-secondary">
                    Error Rate Cap
                  </td>
                  <td className="px-4 py-3 text-right font-mono text-foreground">
                    {sla.error_rate_cap.toFixed(2)}%
                  </td>
                </tr>
                <tr>
                  <td className="px-4 py-3 text-text-secondary">
                    Penalty Credits
                  </td>
                  <td className="px-4 py-3 text-right font-mono text-amber">
                    {formatPrice(sla.penalty_credits)}
                  </td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      )}

      <Separator className="mb-8 bg-uap-border" />

      {/* Ratings section */}
      <div className="mb-8">
        <h3 className="mb-3 text-sm font-semibold text-foreground">Ratings</h3>

        {/* Current rating display */}
        <div className="mb-6 flex items-center gap-3">
          {connector.rating_avg !== null ? (
            <>
              <div className="flex items-center gap-1">
                {Array.from({ length: 5 }).map((_, i) => (
                  <Star
                    key={i}
                    className={cn(
                      "h-5 w-5",
                      i < Math.round(connector.rating_avg!)
                        ? "fill-amber text-amber"
                        : "text-text-muted"
                    )}
                  />
                ))}
              </div>
              <span className="font-mono text-lg text-foreground">
                {connector.rating_avg.toFixed(1)}
              </span>
              <span className="text-sm text-text-muted">
                ({connector.rating_count}{" "}
                {connector.rating_count === 1 ? "review" : "reviews"})
              </span>
            </>
          ) : (
            <span className="text-sm text-text-muted">No ratings yet</span>
          )}
        </div>

        {/* Rating form (authenticated users only) */}
        {isAuthenticated ? (
          <div className="rounded-lg border border-uap-border bg-elevated p-4">
            <h4 className="mb-3 text-sm font-medium text-foreground">
              Submit a Rating
            </h4>
            <div className="space-y-3">
              <div className="flex items-center gap-3">
                <label className="text-xs text-text-muted">Score</label>
                <Select value={ratingScore} onValueChange={setRatingScore}>
                  <SelectTrigger className="w-24 bg-surface border-uap-border">
                    <SelectValue />
                  </SelectTrigger>
                  <SelectContent className="bg-elevated border-uap-border">
                    {[1, 2, 3, 4, 5].map((n) => (
                      <SelectItem key={n} value={String(n)}>
                        {n} {n === 1 ? "star" : "stars"}
                      </SelectItem>
                    ))}
                  </SelectContent>
                </Select>
              </div>

              <div>
                <label className="mb-1 block text-xs text-text-muted">
                  Comment (optional)
                </label>
                <textarea
                  value={ratingComment}
                  onChange={(e) => setRatingComment(e.target.value)}
                  rows={3}
                  placeholder="Share your experience with this connector..."
                  className="w-full rounded-md border border-uap-border bg-surface px-3 py-2 text-sm text-foreground placeholder:text-text-muted focus:outline-none focus:ring-1 focus:ring-ring"
                />
              </div>

              {ratingError && (
                <p className="text-xs text-rose">{ratingError}</p>
              )}
              {ratingSuccess && (
                <p className="text-xs text-emerald">
                  Rating submitted successfully!
                </p>
              )}

              <Button
                onClick={handleSubmitRating}
                disabled={isSubmittingRating}
                size="sm"
                className="bg-gradient-brand text-white hover:bg-gradient-brand-hover"
              >
                <Send className="mr-1.5 h-3.5 w-3.5" />
                {isSubmittingRating ? "Submitting..." : "Submit Rating"}
              </Button>
            </div>
          </div>
        ) : (
          <p className="text-sm text-text-muted">
            <Link href="/login" className="text-gateway hover:underline">
              Sign in
            </Link>{" "}
            to leave a rating.
          </p>
        )}
      </div>
    </div>
  );
}
