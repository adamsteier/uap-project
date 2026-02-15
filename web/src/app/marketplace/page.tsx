"use client";

import { Suspense, useCallback, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { Store } from "lucide-react";
import { apiClient } from "@/lib/api";
import type { MarketplaceListResponse } from "@/lib/types";
import ConnectorCard from "@/components/marketplace/connector-card";
import FilterBar, {
  type FilterState,
} from "@/components/marketplace/filter-bar";
import { Button } from "@/components/ui/button";

function MarketplaceContent() {
  const searchParams = useSearchParams();

  const [connectors, setConnectors] = useState<
    MarketplaceListResponse["connectors"]
  >([]);
  const [totalPages, setTotalPages] = useState(1);
  const [currentPage, setCurrentPage] = useState(1);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filters, setFilters] = useState<FilterState>({
    search: searchParams.get("q") || "",
    category: searchParams.get("category") || "all",
    sort: searchParams.get("sort") || "reliability",
  });

  const fetchConnectors = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const params: Record<string, string> = {
        page: String(currentPage),
        per_page: "12",
      };

      if (filters.search) {
        params.q = filters.search;
      }
      if (filters.category && filters.category !== "all") {
        params.category = filters.category;
      }
      if (filters.sort) {
        params.sort = filters.sort;
      }

      const data = await apiClient.get<MarketplaceListResponse>(
        "/api/marketplace",
        params
      );

      setConnectors(data.connectors);
      setTotalPages(
        Math.max(1, Math.ceil(data.pagination.total / data.pagination.per_page))
      );
    } catch (err) {
      setError(
        err instanceof Error ? err.message : "Failed to load connectors"
      );
    } finally {
      setIsLoading(false);
    }
  }, [currentPage, filters]);

  useEffect(() => {
    fetchConnectors();
  }, [fetchConnectors]);

  const handleFilterChange = useCallback((newFilters: FilterState) => {
    setFilters(newFilters);
    setCurrentPage(1);
  }, []);

  return (
    <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
      {/* Page header */}
      <div className="mb-8">
        <div className="flex items-center gap-3 mb-2">
          <Store className="h-6 w-6 text-gateway" />
          <h1 className="text-3xl font-bold tracking-tight sm:text-4xl">
            <span className="text-gradient">Connector Marketplace</span>
          </h1>
        </div>
        <p className="text-text-secondary">
          Browse, compare, and select connectors for your AI workflows.
        </p>
      </div>

      {/* Filter bar */}
      <div className="mb-6">
        <FilterBar onFilterChange={handleFilterChange} />
      </div>

      {/* Loading skeletons */}
      {isLoading && (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {Array.from({ length: 6 }).map((_, i) => (
            <div
              key={i}
              className="rounded-xl border border-uap-border bg-elevated p-6 animate-pulse"
            >
              <div className="flex items-start justify-between mb-4">
                <div>
                  <div className="h-4 w-32 rounded bg-surface" />
                  <div className="mt-2 h-3 w-20 rounded bg-surface" />
                </div>
                <div className="h-5 w-14 rounded bg-surface" />
              </div>
              <div className="space-y-3">
                <div className="h-3 w-full rounded bg-surface" />
                <div className="h-3 w-3/4 rounded bg-surface" />
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Error state */}
      {!isLoading && error && (
        <div className="flex flex-col items-center justify-center py-20 text-center">
          <p className="text-rose mb-4">{error}</p>
          <Button
            variant="outline"
            onClick={fetchConnectors}
            className="border-uap-border"
          >
            Try Again
          </Button>
        </div>
      )}

      {/* Empty state */}
      {!isLoading && !error && connectors.length === 0 && (
        <div className="flex flex-col items-center justify-center py-20 text-center">
          <Store className="mb-4 h-12 w-12 text-text-muted" />
          <p className="text-lg font-medium text-foreground">
            No connectors found
          </p>
          <p className="mt-1 text-sm text-text-muted">
            Try adjusting your search or filter criteria.
          </p>
        </div>
      )}

      {/* Connector grid */}
      {!isLoading && !error && connectors.length > 0 && (
        <>
          <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {connectors.map((connector) => (
              <ConnectorCard key={connector.id} connector={connector} />
            ))}
          </div>

          {/* Pagination */}
          {totalPages > 1 && (
            <div className="mt-8 flex items-center justify-center gap-2">
              <Button
                variant="outline"
                size="sm"
                disabled={currentPage === 1}
                onClick={() => setCurrentPage((p) => Math.max(1, p - 1))}
                className="border-uap-border"
              >
                Previous
              </Button>
              <span className="px-4 font-mono text-sm text-text-secondary">
                {currentPage} / {totalPages}
              </span>
              <Button
                variant="outline"
                size="sm"
                disabled={currentPage === totalPages}
                onClick={() =>
                  setCurrentPage((p) => Math.min(totalPages, p + 1))
                }
                className="border-uap-border"
              >
                Next
              </Button>
            </div>
          )}
        </>
      )}
    </div>
  );
}

export default function MarketplacePage() {
  return (
    <Suspense
      fallback={
        <div className="mx-auto max-w-7xl px-4 py-10 sm:px-6 lg:px-8">
          <div className="h-10 w-64 animate-pulse rounded bg-surface" />
        </div>
      }
    >
      <MarketplaceContent />
    </Suspense>
  );
}
