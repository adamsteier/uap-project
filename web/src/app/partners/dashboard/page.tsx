"use client";

import { useState, useEffect, useCallback } from "react";
import { apiClient, ApiClientError } from "@/lib/api";
import { formatPrice, formatDate } from "@/lib/utils";
import {
  PartnerDashboard,
  PartnerConnector,
  Settlement,
  SettlementListResponse,
} from "@/lib/types";
import {
  Card,
  CardContent,
  CardHeader,
  CardTitle,
  CardDescription,
} from "@/components/ui/card";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import { Button } from "@/components/ui/button";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  Dialog,
  DialogContent,
  DialogHeader,
  DialogTitle,
  DialogDescription,
  DialogTrigger,
  DialogFooter,
} from "@/components/ui/dialog";
import {
  Blocks,
  CheckCircle,
  DollarSign,
  Wallet,
  Loader2,
  AlertCircle,
  ArrowRight,
  Plus,
  Search,
} from "lucide-react";

function StatusBadge({ status }: { status: string }) {
  const lower = status.toLowerCase();
  if (lower === "active" || lower === "healthy" || lower === "paid") {
    return (
      <Badge className="border-emerald/30 bg-emerald/10 text-emerald">
        {status}
      </Badge>
    );
  }
  if (lower === "pending" || lower === "in_review" || lower === "processing") {
    return (
      <Badge className="border-amber/30 bg-amber/10 text-amber">
        {status}
      </Badge>
    );
  }
  if (
    lower === "inactive" ||
    lower === "rejected" ||
    lower === "failed" ||
    lower === "unhealthy"
  ) {
    return (
      <Badge className="border-rose/30 bg-rose/10 text-rose">{status}</Badge>
    );
  }
  return (
    <Badge className="border-uap-border bg-surface text-text-secondary">
      {status}
    </Badge>
  );
}

interface ConnectorSubmitForm {
  capability: string;
  version: string;
  endpoint_url: string;
}

export default function PartnerDashboardPage() {
  const [partnerId, setPartnerId] = useState("");
  const [partnerIdInput, setPartnerIdInput] = useState("");
  const [dashboard, setDashboard] = useState<PartnerDashboard | null>(null);
  const [settlements, setSettlements] = useState<Settlement[]>([]);
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Submit connector dialog
  const [dialogOpen, setDialogOpen] = useState(false);
  const [connectorForm, setConnectorForm] = useState<ConnectorSubmitForm>({
    capability: "",
    version: "",
    endpoint_url: "",
  });
  const [submitLoading, setSubmitLoading] = useState(false);
  const [submitError, setSubmitError] = useState<string | null>(null);
  const [submitSuccess, setSubmitSuccess] = useState(false);

  const fetchDashboard = useCallback(async (id: string) => {
    setIsLoading(true);
    setError(null);
    try {
      const [dashboardData, settlementsData] = await Promise.all([
        apiClient.get<PartnerDashboard>(`/api/partners/${id}/dashboard`),
        apiClient.get<SettlementListResponse>(
          `/api/partners/${id}/settlements`
        ),
      ]);
      setDashboard(dashboardData);
      setSettlements(settlementsData.settlements);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.detail);
      } else {
        setError("Failed to load dashboard. Please check your Partner ID.");
      }
    } finally {
      setIsLoading(false);
    }
  }, []);

  function handleLoadDashboard(e: React.FormEvent) {
    e.preventDefault();
    if (!partnerIdInput.trim()) {
      setError("Please enter your Partner ID.");
      return;
    }
    setPartnerId(partnerIdInput.trim());
  }

  useEffect(() => {
    if (partnerId) {
      fetchDashboard(partnerId);
    }
  }, [partnerId, fetchDashboard]);

  async function handleSubmitConnector(e: React.FormEvent) {
    e.preventDefault();
    setSubmitError(null);
    setSubmitSuccess(false);

    if (
      !connectorForm.capability.trim() ||
      !connectorForm.version.trim() ||
      !connectorForm.endpoint_url.trim()
    ) {
      setSubmitError("All fields are required.");
      return;
    }

    setSubmitLoading(true);
    try {
      await apiClient.post(`/api/partners/${partnerId}/connectors`, {
        capability: connectorForm.capability.trim(),
        version: connectorForm.version.trim(),
        endpoint_url: connectorForm.endpoint_url.trim(),
      });
      setSubmitSuccess(true);
      setConnectorForm({ capability: "", version: "", endpoint_url: "" });
      // Refresh dashboard data
      fetchDashboard(partnerId);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setSubmitError(err.detail);
      } else {
        setSubmitError("Failed to submit connector. Please try again.");
      }
    } finally {
      setSubmitLoading(false);
    }
  }

  // Partner ID input screen
  if (!partnerId || !dashboard) {
    return (
      <main className="min-h-screen bg-background">
        <div className="flex min-h-screen items-center justify-center p-4">
          <div className="w-full max-w-md">
            <div className="mb-8 text-center">
              <h1 className="text-3xl font-bold text-gradient">
                Partner Dashboard
              </h1>
              <p className="mt-2 text-sm text-text-secondary">
                Enter your Partner ID to access your dashboard
              </p>
            </div>

            <Card className="border-uap-border bg-elevated">
              <CardContent className="pt-6">
                <form onSubmit={handleLoadDashboard} className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="partner-id" className="text-text-secondary">
                      Partner ID
                    </Label>
                    <div className="relative">
                      <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-muted" />
                      <Input
                        id="partner-id"
                        placeholder="Enter your partner ID"
                        value={partnerIdInput}
                        onChange={(e) => setPartnerIdInput(e.target.value)}
                        className="pl-10 bg-surface border-uap-border"
                        disabled={isLoading}
                      />
                    </div>
                  </div>

                  {error && (
                    <div className="flex items-start gap-2 rounded-lg border border-rose/30 bg-rose/10 p-3">
                      <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose" />
                      <p className="text-sm text-rose">{error}</p>
                    </div>
                  )}

                  <Button
                    type="submit"
                    className="w-full bg-gateway hover:bg-gateway-dim"
                    disabled={isLoading}
                  >
                    {isLoading ? (
                      <Loader2 className="h-4 w-4 animate-spin" />
                    ) : (
                      <>
                        Load Dashboard
                        <ArrowRight className="ml-2 h-4 w-4" />
                      </>
                    )}
                  </Button>
                </form>
              </CardContent>
            </Card>
          </div>
        </div>
      </main>
    );
  }

  // Dashboard view
  return (
    <main className="min-h-screen bg-background">
      <div className="mx-auto max-w-6xl px-6 py-10">
        {/* Header */}
        <div className="mb-8">
          <h1 className="text-3xl font-bold tracking-tight">
            <span className="text-gradient">Partner Dashboard</span>
          </h1>
          <p className="mt-1 text-sm text-text-secondary">
            {dashboard.company_name} &mdash;{" "}
            <span className="font-mono text-text-muted">
              {dashboard.partner_id}
            </span>
          </p>
        </div>

        {/* Stats Row */}
        <div className="mb-8 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
          <Card className="border-uap-border bg-surface">
            <CardContent className="flex items-center gap-4 p-5">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-gateway/10">
                <Blocks className="h-5 w-5 text-gateway" />
              </div>
              <div>
                <p className="text-xs text-text-muted">Total Connectors</p>
                <p className="text-2xl font-bold text-foreground">
                  {dashboard.total_connectors}
                </p>
              </div>
            </CardContent>
          </Card>

          <Card className="border-uap-border bg-surface">
            <CardContent className="flex items-center gap-4 p-5">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-emerald/10">
                <CheckCircle className="h-5 w-5 text-emerald" />
              </div>
              <div>
                <p className="text-xs text-text-muted">Active Connectors</p>
                <p className="text-2xl font-bold text-foreground">
                  {dashboard.active_connectors}
                </p>
              </div>
            </CardContent>
          </Card>

          <Card className="border-uap-border bg-surface">
            <CardContent className="flex items-center gap-4 p-5">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-cyan/10">
                <DollarSign className="h-5 w-5 text-cyan" />
              </div>
              <div>
                <p className="text-xs text-text-muted">Total Revenue</p>
                <p className="text-2xl font-bold text-foreground">
                  {formatPrice(dashboard.total_revenue_usd)}
                </p>
              </div>
            </CardContent>
          </Card>

          <Card className="border-uap-border bg-surface">
            <CardContent className="flex items-center gap-4 p-5">
              <div className="flex h-10 w-10 shrink-0 items-center justify-center rounded-lg bg-amber/10">
                <Wallet className="h-5 w-5 text-amber" />
              </div>
              <div>
                <p className="text-xs text-text-muted">Total Payouts</p>
                <p className="text-2xl font-bold text-foreground">
                  {formatPrice(dashboard.total_payouts_usd)}
                </p>
              </div>
            </CardContent>
          </Card>
        </div>

        {/* Connectors Table */}
        <div className="mb-8">
          <div className="mb-4 flex items-center justify-between">
            <h2 className="text-xl font-semibold text-foreground">
              Connectors
            </h2>
            <Dialog open={dialogOpen} onOpenChange={setDialogOpen}>
              <DialogTrigger asChild>
                <Button
                  size="sm"
                  className="bg-gateway hover:bg-gateway-dim"
                  onClick={() => {
                    setSubmitSuccess(false);
                    setSubmitError(null);
                  }}
                >
                  <Plus className="mr-1 h-4 w-4" />
                  Submit Connector
                </Button>
              </DialogTrigger>
              <DialogContent className="border-uap-border bg-elevated">
                <DialogHeader>
                  <DialogTitle className="text-foreground">
                    Submit New Connector
                  </DialogTitle>
                  <DialogDescription className="text-text-secondary">
                    Register a new connector for review. It will be available in
                    the marketplace once approved.
                  </DialogDescription>
                </DialogHeader>
                <form onSubmit={handleSubmitConnector} className="space-y-4">
                  <div className="space-y-2">
                    <Label
                      htmlFor="capability"
                      className="text-text-secondary"
                    >
                      Capability
                    </Label>
                    <Input
                      id="capability"
                      placeholder="e.g. web_search, code_exec"
                      value={connectorForm.capability}
                      onChange={(e) =>
                        setConnectorForm((prev) => ({
                          ...prev,
                          capability: e.target.value,
                        }))
                      }
                      className="bg-surface border-uap-border"
                      disabled={submitLoading}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label htmlFor="version" className="text-text-secondary">
                      Version
                    </Label>
                    <Input
                      id="version"
                      placeholder="e.g. 1.0.0"
                      value={connectorForm.version}
                      onChange={(e) =>
                        setConnectorForm((prev) => ({
                          ...prev,
                          version: e.target.value,
                        }))
                      }
                      className="bg-surface border-uap-border"
                      disabled={submitLoading}
                    />
                  </div>
                  <div className="space-y-2">
                    <Label
                      htmlFor="endpoint_url"
                      className="text-text-secondary"
                    >
                      Endpoint URL
                    </Label>
                    <Input
                      id="endpoint_url"
                      placeholder="https://api.yourservice.com/v1/execute"
                      value={connectorForm.endpoint_url}
                      onChange={(e) =>
                        setConnectorForm((prev) => ({
                          ...prev,
                          endpoint_url: e.target.value,
                        }))
                      }
                      className="bg-surface border-uap-border"
                      disabled={submitLoading}
                    />
                  </div>

                  {submitError && (
                    <div className="flex items-start gap-2 rounded-lg border border-rose/30 bg-rose/10 p-3">
                      <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose" />
                      <p className="text-sm text-rose">{submitError}</p>
                    </div>
                  )}

                  {submitSuccess && (
                    <div className="rounded-lg border border-emerald/30 bg-emerald/10 p-3">
                      <p className="text-sm text-emerald">
                        Connector submitted for review.
                      </p>
                    </div>
                  )}

                  <DialogFooter>
                    <Button
                      type="submit"
                      className="bg-gateway hover:bg-gateway-dim"
                      disabled={submitLoading}
                    >
                      {submitLoading ? (
                        <Loader2 className="h-4 w-4 animate-spin" />
                      ) : (
                        "Submit Connector"
                      )}
                    </Button>
                  </DialogFooter>
                </form>
              </DialogContent>
            </Dialog>
          </div>

          <Card className="border-uap-border bg-surface">
            <Table>
              <TableHeader>
                <TableRow className="border-uap-border hover:bg-transparent">
                  <TableHead className="text-text-muted">ID</TableHead>
                  <TableHead className="text-text-muted">Capability</TableHead>
                  <TableHead className="text-text-muted">Version</TableHead>
                  <TableHead className="text-text-muted">Status</TableHead>
                  <TableHead className="text-text-muted">Review</TableHead>
                  <TableHead className="text-text-muted text-right">
                    Calls
                  </TableHead>
                  <TableHead className="text-text-muted text-right">
                    Revenue
                  </TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {dashboard.connectors.length === 0 ? (
                  <TableRow className="border-uap-border">
                    <TableCell
                      colSpan={7}
                      className="py-8 text-center text-text-muted"
                    >
                      No connectors yet. Submit your first connector to get
                      started.
                    </TableCell>
                  </TableRow>
                ) : (
                  dashboard.connectors.map((connector: PartnerConnector) => (
                    <TableRow
                      key={connector.id}
                      className="border-uap-border"
                    >
                      <TableCell className="font-mono text-xs text-text-secondary">
                        {connector.id.slice(0, 8)}...
                      </TableCell>
                      <TableCell className="font-mono text-sm text-foreground">
                        {connector.capability}
                      </TableCell>
                      <TableCell className="font-mono text-sm text-text-secondary">
                        {connector.version}
                      </TableCell>
                      <TableCell>
                        <StatusBadge status={connector.status} />
                      </TableCell>
                      <TableCell>
                        <StatusBadge status={connector.review_status} />
                      </TableCell>
                      <TableCell className="text-right font-mono text-sm text-foreground">
                        {connector.total_calls.toLocaleString()}
                      </TableCell>
                      <TableCell className="text-right font-mono text-sm text-emerald">
                        {formatPrice(connector.revenue_usd)}
                      </TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </Card>
        </div>

        {/* Settlement History */}
        <div>
          <h2 className="mb-4 text-xl font-semibold text-foreground">
            Settlement History
          </h2>
          <Card className="border-uap-border bg-surface">
            <Table>
              <TableHeader>
                <TableRow className="border-uap-border hover:bg-transparent">
                  <TableHead className="text-text-muted">ID</TableHead>
                  <TableHead className="text-text-muted">Period</TableHead>
                  <TableHead className="text-text-muted text-right">
                    Amount
                  </TableHead>
                  <TableHead className="text-text-muted">Status</TableHead>
                  <TableHead className="text-text-muted">Paid At</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {settlements.length === 0 ? (
                  <TableRow className="border-uap-border">
                    <TableCell
                      colSpan={5}
                      className="py-8 text-center text-text-muted"
                    >
                      No settlements yet.
                    </TableCell>
                  </TableRow>
                ) : (
                  settlements.map((settlement: Settlement) => (
                    <TableRow
                      key={settlement.id}
                      className="border-uap-border"
                    >
                      <TableCell className="font-mono text-xs text-text-secondary">
                        {settlement.id.slice(0, 8)}...
                      </TableCell>
                      <TableCell className="text-sm text-text-secondary">
                        {formatDate(settlement.period_start)} &mdash;{" "}
                        {formatDate(settlement.period_end)}
                      </TableCell>
                      <TableCell className="text-right font-mono text-sm text-foreground">
                        {formatPrice(settlement.amount_usd)}
                      </TableCell>
                      <TableCell>
                        <StatusBadge status={settlement.status} />
                      </TableCell>
                      <TableCell className="text-sm text-text-secondary">
                        {settlement.paid_at
                          ? formatDate(settlement.paid_at)
                          : "--"}
                      </TableCell>
                    </TableRow>
                  ))
                )}
              </TableBody>
            </Table>
          </Card>
        </div>
      </div>
    </main>
  );
}
