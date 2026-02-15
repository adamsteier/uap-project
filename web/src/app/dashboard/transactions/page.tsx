"use client";

import { useEffect, useState, useCallback } from "react";
import { apiClient, ApiClientError } from "@/lib/api";
import { Transaction, TransactionListResponse } from "@/lib/types";
import { cn, formatPrice, formatDate, formatLatency, truncate } from "@/lib/utils";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "@/components/ui/select";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  ArrowLeftRight,
  ChevronLeft,
  ChevronRight,
  AlertCircle,
  Loader2,
  Check,
  X,
} from "lucide-react";

function StatusBadge({ status }: { status: string }) {
  const normalized = status.toLowerCase();
  let colorClass = "bg-text-muted/20 text-text-muted";
  if (normalized === "success" || normalized === "completed") {
    colorClass = "bg-emerald/15 text-emerald border-emerald/30";
  } else if (normalized === "pending" || normalized === "processing") {
    colorClass = "bg-amber/15 text-amber border-amber/30";
  } else if (normalized === "failed" || normalized === "error") {
    colorClass = "bg-rose/15 text-rose border-rose/30";
  }
  return (
    <Badge variant="outline" className={cn("text-xs capitalize", colorClass)}>
      {status}
    </Badge>
  );
}

function TableSkeleton() {
  return (
    <div className="space-y-3 p-4">
      {Array.from({ length: 8 }).map((_, i) => (
        <div key={i} className="flex gap-4">
          <div className="h-4 w-20 animate-pulse rounded bg-surface" />
          <div className="h-4 w-16 animate-pulse rounded bg-surface" />
          <div className="h-4 w-16 animate-pulse rounded bg-surface" />
          <div className="h-4 w-14 animate-pulse rounded bg-surface" />
          <div className="h-4 w-14 animate-pulse rounded bg-surface" />
          <div className="h-4 w-14 animate-pulse rounded bg-surface" />
          <div className="h-4 w-14 animate-pulse rounded bg-surface" />
          <div className="h-4 w-10 animate-pulse rounded bg-surface" />
          <div className="h-4 w-24 animate-pulse rounded bg-surface" />
        </div>
      ))}
    </div>
  );
}

export default function TransactionsPage() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Pagination
  const [page, setPage] = useState(1);
  const [totalPages, setTotalPages] = useState(1);
  const perPage = 20;

  // Filters
  const [statusFilter, setStatusFilter] = useState<string>("all");
  const [dateFrom, setDateFrom] = useState("");
  const [dateTo, setDateTo] = useState("");

  const fetchTransactions = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const params: Record<string, string> = {
        page: page.toString(),
        per_page: perPage.toString(),
      };

      if (statusFilter && statusFilter !== "all") {
        params.status = statusFilter;
      }
      if (dateFrom) {
        params.date_from = dateFrom;
      }
      if (dateTo) {
        params.date_to = dateTo;
      }

      const data = await apiClient.get<TransactionListResponse>(
        "/api/transactions",
        params
      );
      setTransactions(data.transactions);
      setTotalPages(
        Math.max(1, Math.ceil(data.pagination.total / data.pagination.per_page))
      );
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.detail);
      } else {
        setError("Failed to load transactions.");
      }
    } finally {
      setIsLoading(false);
    }
  }, [page, statusFilter, dateFrom, dateTo]);

  useEffect(() => {
    fetchTransactions();
  }, [fetchTransactions]);

  function handleFilterReset() {
    setStatusFilter("all");
    setDateFrom("");
    setDateTo("");
    setPage(1);
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-foreground">Transactions</h2>
        <p className="text-sm text-text-secondary">
          Full history of your API calls
        </p>
      </div>

      {error && (
        <div className="flex items-start gap-2 rounded-lg border border-rose/30 bg-rose/10 p-4">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose" />
          <p className="text-sm text-rose">{error}</p>
        </div>
      )}

      {/* Filters */}
      <Card className="border-uap-border bg-elevated">
        <CardContent className="pt-6">
          <div className="flex flex-wrap items-end gap-4">
            <div className="space-y-1.5">
              <Label className="text-text-secondary text-xs">Status</Label>
              <Select
                value={statusFilter}
                onValueChange={(value) => {
                  setStatusFilter(value);
                  setPage(1);
                }}
              >
                <SelectTrigger className="w-[140px] bg-surface border-uap-border">
                  <SelectValue placeholder="All statuses" />
                </SelectTrigger>
                <SelectContent className="bg-elevated border-uap-border">
                  <SelectItem value="all">All</SelectItem>
                  <SelectItem value="success">Success</SelectItem>
                  <SelectItem value="failed">Failed</SelectItem>
                  <SelectItem value="pending">Pending</SelectItem>
                </SelectContent>
              </Select>
            </div>

            <div className="space-y-1.5">
              <Label className="text-text-secondary text-xs">From</Label>
              <Input
                type="date"
                value={dateFrom}
                onChange={(e) => {
                  setDateFrom(e.target.value);
                  setPage(1);
                }}
                className="w-[160px] bg-surface border-uap-border"
              />
            </div>

            <div className="space-y-1.5">
              <Label className="text-text-secondary text-xs">To</Label>
              <Input
                type="date"
                value={dateTo}
                onChange={(e) => {
                  setDateTo(e.target.value);
                  setPage(1);
                }}
                className="w-[160px] bg-surface border-uap-border"
              />
            </div>

            <Button
              variant="ghost"
              size="sm"
              onClick={handleFilterReset}
              className="text-text-muted"
            >
              Reset
            </Button>
          </div>
        </CardContent>
      </Card>

      {/* Table */}
      <Card className="border-uap-border bg-elevated">
        <CardContent className="p-0">
          {isLoading ? (
            <TableSkeleton />
          ) : transactions.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-16 text-center">
              <ArrowLeftRight className="mb-3 h-8 w-8 text-text-muted" />
              <p className="text-sm text-text-secondary">
                No transactions found
              </p>
              <p className="mt-1 text-xs text-text-muted">
                Try adjusting your filters or make some API calls.
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow className="border-uap-border hover:bg-transparent">
                    <TableHead className="text-text-muted">ID</TableHead>
                    <TableHead className="text-text-muted">Connector</TableHead>
                    <TableHead className="text-text-muted">Capability</TableHead>
                    <TableHead className="text-text-muted">Status</TableHead>
                    <TableHead className="text-right text-text-muted">
                      Latency
                    </TableHead>
                    <TableHead className="text-right text-text-muted">
                      Cost
                    </TableHead>
                    <TableHead className="text-text-muted">Payment</TableHead>
                    <TableHead className="text-center text-text-muted">
                      Cache
                    </TableHead>
                    <TableHead className="text-right text-text-muted">
                      Date
                    </TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {transactions.map((tx) => (
                    <TableRow
                      key={tx.id}
                      className="border-uap-border hover:bg-surface/50"
                    >
                      <TableCell className="font-mono text-xs text-text-secondary">
                        {truncate(tx.id, 12)}
                      </TableCell>
                      <TableCell className="text-sm text-foreground">
                        {tx.connector_id}
                      </TableCell>
                      <TableCell className="text-sm text-text-secondary">
                        {tx.capability_id}
                      </TableCell>
                      <TableCell>
                        <StatusBadge status={tx.status} />
                      </TableCell>
                      <TableCell className="text-right font-mono text-sm text-cyan">
                        {formatLatency(tx.latency_ms)}
                      </TableCell>
                      <TableCell className="text-right font-mono text-sm text-foreground">
                        {formatPrice(tx.cost_usd)}
                      </TableCell>
                      <TableCell className="text-sm text-text-secondary capitalize">
                        {tx.payment_method}
                      </TableCell>
                      <TableCell className="text-center">
                        {tx.cache_hit ? (
                          <Check className="mx-auto h-4 w-4 text-emerald" />
                        ) : (
                          <X className="mx-auto h-4 w-4 text-text-muted" />
                        )}
                      </TableCell>
                      <TableCell className="text-right text-xs text-text-secondary whitespace-nowrap">
                        {formatDate(tx.created_at)}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}

          {/* Pagination */}
          {!isLoading && transactions.length > 0 && (
            <div className="flex items-center justify-between border-t border-uap-border px-4 py-3">
              <p className="text-sm text-text-muted">
                Page {page} of {totalPages}
              </p>
              <div className="flex items-center gap-2">
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setPage((p) => Math.max(1, p - 1))}
                  disabled={page <= 1}
                  className="border-uap-border"
                >
                  <ChevronLeft className="h-4 w-4" />
                  Previous
                </Button>
                <Button
                  variant="outline"
                  size="sm"
                  onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                  disabled={page >= totalPages}
                  className="border-uap-border"
                >
                  Next
                  <ChevronRight className="h-4 w-4" />
                </Button>
              </div>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
