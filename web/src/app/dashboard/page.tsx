"use client";

import { useEffect, useState, useCallback } from "react";
import { apiClient, ApiClientError } from "@/lib/api";
import {
  AccountDetail,
  Transaction,
  TransactionListResponse,
} from "@/lib/types";
import { cn, formatPrice, formatDate, truncate } from "@/lib/utils";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Badge } from "@/components/ui/badge";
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
  DollarSign,
  TrendingDown,
  Shield,
  AlertCircle,
  Loader2,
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

function StatCardSkeleton() {
  return (
    <Card className="border-uap-border bg-elevated">
      <CardHeader className="flex flex-row items-center justify-between pb-2">
        <div className="h-4 w-24 animate-pulse rounded bg-surface" />
        <div className="h-8 w-8 animate-pulse rounded bg-surface" />
      </CardHeader>
      <CardContent>
        <div className="h-8 w-20 animate-pulse rounded bg-surface" />
      </CardContent>
    </Card>
  );
}

function TableSkeleton() {
  return (
    <div className="space-y-3">
      {Array.from({ length: 5 }).map((_, i) => (
        <div key={i} className="flex gap-4">
          <div className="h-4 w-24 animate-pulse rounded bg-surface" />
          <div className="h-4 w-20 animate-pulse rounded bg-surface" />
          <div className="h-4 w-20 animate-pulse rounded bg-surface" />
          <div className="h-4 w-16 animate-pulse rounded bg-surface" />
          <div className="h-4 w-16 animate-pulse rounded bg-surface" />
          <div className="h-4 w-28 animate-pulse rounded bg-surface" />
        </div>
      ))}
    </div>
  );
}

export default function DashboardOverview() {
  const [account, setAccount] = useState<AccountDetail | null>(null);
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [isLoadingAccount, setIsLoadingAccount] = useState(true);
  const [isLoadingTx, setIsLoadingTx] = useState(true);
  const [error, setError] = useState<string | null>(null);

  const fetchData = useCallback(async () => {
    setError(null);

    try {
      const [accountData, txData] = await Promise.all([
        apiClient.get<AccountDetail>("/api/account"),
        apiClient.get<TransactionListResponse>("/api/transactions", {
          per_page: "10",
        }),
      ]);
      setAccount(accountData);
      setTransactions(txData.transactions);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.detail);
      } else {
        setError("Failed to load dashboard data.");
      }
    } finally {
      setIsLoadingAccount(false);
      setIsLoadingTx(false);
    }
  }, []);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const dailyRemaining =
    account && account.daily_spend_limit !== null
      ? account.daily_spend_limit - account.daily_spend_used
      : null;

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-foreground">Overview</h2>
        <p className="text-sm text-text-secondary">
          Your account at a glance
        </p>
      </div>

      {error && (
        <div className="flex items-start gap-2 rounded-lg border border-rose/30 bg-rose/10 p-4">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose" />
          <p className="text-sm text-rose">{error}</p>
        </div>
      )}

      {/* Stats cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {isLoadingAccount ? (
          <>
            <StatCardSkeleton />
            <StatCardSkeleton />
            <StatCardSkeleton />
            <StatCardSkeleton />
          </>
        ) : account ? (
          <>
            <Card className="border-uap-border bg-elevated">
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium text-text-secondary">
                  Total Transactions
                </CardTitle>
                <ArrowLeftRight className="h-4 w-4 text-text-muted" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold font-mono text-foreground">
                  {account.total_transactions.toLocaleString()}
                </div>
              </CardContent>
            </Card>

            <Card className="border-uap-border bg-elevated">
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium text-text-secondary">
                  Total Spend
                </CardTitle>
                <DollarSign className="h-4 w-4 text-text-muted" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold font-mono text-foreground">
                  {formatPrice(account.total_spend_usd)}
                </div>
              </CardContent>
            </Card>

            <Card className="border-uap-border bg-elevated">
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium text-text-secondary">
                  Daily Remaining
                </CardTitle>
                <TrendingDown className="h-4 w-4 text-text-muted" />
              </CardHeader>
              <CardContent>
                <div
                  className={cn(
                    "text-2xl font-bold font-mono",
                    dailyRemaining !== null && dailyRemaining < 1
                      ? "text-amber"
                      : "text-foreground"
                  )}
                >
                  {dailyRemaining !== null
                    ? formatPrice(dailyRemaining)
                    : "No limit"}
                </div>
              </CardContent>
            </Card>

            <Card className="border-uap-border bg-elevated">
              <CardHeader className="flex flex-row items-center justify-between pb-2">
                <CardTitle className="text-sm font-medium text-text-secondary">
                  Trust Tier
                </CardTitle>
                <Shield className="h-4 w-4 text-text-muted" />
              </CardHeader>
              <CardContent>
                <div className="flex items-center gap-2">
                  <span className="text-2xl font-bold font-mono text-foreground">
                    {account.trust_tier}
                  </span>
                  <Badge
                    variant="outline"
                    className={cn(
                      "text-xs",
                      account.trust_tier >= 3
                        ? "border-emerald/30 text-emerald"
                        : account.trust_tier >= 2
                        ? "border-amber/30 text-amber"
                        : "border-text-muted/30 text-text-muted"
                    )}
                  >
                    Tier {account.trust_tier}
                  </Badge>
                </div>
              </CardContent>
            </Card>
          </>
        ) : null}
      </div>

      {/* Recent transactions */}
      <Card className="border-uap-border bg-elevated">
        <CardHeader>
          <CardTitle className="text-base text-foreground">
            Recent Transactions
          </CardTitle>
        </CardHeader>
        <CardContent>
          {isLoadingTx ? (
            <TableSkeleton />
          ) : transactions.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-12 text-center">
              <ArrowLeftRight className="mb-3 h-8 w-8 text-text-muted" />
              <p className="text-sm text-text-secondary">
                No transactions yet
              </p>
              <p className="mt-1 text-xs text-text-muted">
                Transactions will appear here once you start making API calls.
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
                      Cost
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
                      <TableCell className="text-right font-mono text-sm text-foreground">
                        {formatPrice(tx.cost_usd)}
                      </TableCell>
                      <TableCell className="text-right text-xs text-text-secondary">
                        {formatDate(tx.created_at)}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </div>
          )}
        </CardContent>
      </Card>
    </div>
  );
}
