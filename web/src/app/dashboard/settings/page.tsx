"use client";

import { useEffect, useState, useCallback } from "react";
import { apiClient, ApiClientError } from "@/lib/api";
import { AccountDetail, PreferencesUpdate } from "@/lib/types";
import { cn } from "@/lib/utils";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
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
  Settings,
  Save,
  AlertCircle,
  CheckCircle2,
  Loader2,
} from "lucide-react";

export default function SettingsPage() {
  const [account, setAccount] = useState<AccountDetail | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isSaving, setIsSaving] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [success, setSuccess] = useState<string | null>(null);

  // Form fields
  const [routingStrategy, setRoutingStrategy] = useState<string>("auto");
  const [dailySpendLimit, setDailySpendLimit] = useState<string>("");
  const [preferredConnectors, setPreferredConnectors] = useState<string>("");

  const fetchAccount = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const data = await apiClient.get<AccountDetail>("/api/account");
      setAccount(data);
      setRoutingStrategy(data.routing_strategy);
      setDailySpendLimit(
        data.daily_spend_limit !== null ? data.daily_spend_limit.toString() : ""
      );
      setPreferredConnectors(
        Object.keys(data.preferred_connectors).length > 0
          ? JSON.stringify(data.preferred_connectors, null, 2)
          : ""
      );
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.detail);
      } else {
        setError("Failed to load account settings.");
      }
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchAccount();
  }, [fetchAccount]);

  async function handleSave(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setSuccess(null);
    setIsSaving(true);

    try {
      const payload: PreferencesUpdate = {
        routing_strategy: routingStrategy as "auto" | "cheapest" | "fastest",
      };

      if (dailySpendLimit.trim() !== "") {
        const parsed = parseFloat(dailySpendLimit);
        if (isNaN(parsed) || parsed < 0) {
          setError("Daily spend limit must be a positive number.");
          setIsSaving(false);
          return;
        }
        payload.daily_spend_limit = parsed;
      } else {
        payload.daily_spend_limit = null;
      }

      if (preferredConnectors.trim() !== "") {
        try {
          const parsed = JSON.parse(preferredConnectors);
          if (typeof parsed === "object" && parsed !== null && !Array.isArray(parsed)) {
            payload.preferred_connectors = parsed;
          } else {
            setError(
              "Preferred connectors must be a JSON object mapping capability IDs to connector IDs."
            );
            setIsSaving(false);
            return;
          }
        } catch {
          setError("Preferred connectors must be valid JSON.");
          setIsSaving(false);
          return;
        }
      } else {
        payload.preferred_connectors = {};
      }

      await apiClient.put("/api/account/preferences", payload);
      setSuccess("Preferences saved successfully.");

      // Clear success after a few seconds
      setTimeout(() => setSuccess(null), 4000);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.detail);
      } else {
        setError("Failed to save preferences.");
      }
    } finally {
      setIsSaving(false);
    }
  }

  if (isLoading) {
    return (
      <div className="space-y-6">
        <div>
          <h2 className="text-2xl font-bold text-foreground">Settings</h2>
          <p className="text-sm text-text-secondary">
            Manage your account preferences
          </p>
        </div>
        <div className="flex items-center justify-center py-16">
          <Loader2 className="h-8 w-8 animate-spin text-gateway" />
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold text-foreground">Settings</h2>
        <p className="text-sm text-text-secondary">
          Manage your account preferences
        </p>
      </div>

      {error && (
        <div className="flex items-start gap-2 rounded-lg border border-rose/30 bg-rose/10 p-4">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose" />
          <p className="text-sm text-rose">{error}</p>
        </div>
      )}

      {success && (
        <div className="flex items-start gap-2 rounded-lg border border-emerald/30 bg-emerald/10 p-4">
          <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald" />
          <p className="text-sm text-emerald">{success}</p>
        </div>
      )}

      <form onSubmit={handleSave} className="space-y-6">
        {/* Routing strategy */}
        <Card className="border-uap-border bg-elevated">
          <CardHeader>
            <CardTitle className="text-base text-foreground">
              Routing Strategy
            </CardTitle>
            <CardDescription className="text-text-muted">
              Choose how UAP routes your requests across available connectors.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <Select value={routingStrategy} onValueChange={setRoutingStrategy}>
              <SelectTrigger className="w-full max-w-xs bg-surface border-uap-border">
                <SelectValue />
              </SelectTrigger>
              <SelectContent className="bg-elevated border-uap-border">
                <SelectItem value="auto">
                  Auto (balanced cost and speed)
                </SelectItem>
                <SelectItem value="cheapest">
                  Cheapest (minimize cost)
                </SelectItem>
                <SelectItem value="fastest">
                  Fastest (minimize latency)
                </SelectItem>
              </SelectContent>
            </Select>
          </CardContent>
        </Card>

        {/* Daily spend limit */}
        <Card className="border-uap-border bg-elevated">
          <CardHeader>
            <CardTitle className="text-base text-foreground">
              Daily Spend Limit
            </CardTitle>
            <CardDescription className="text-text-muted">
              Set a maximum daily spend in USD. Leave empty for no limit.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <div className="flex items-center gap-2 max-w-xs">
              <span className="text-text-secondary">$</span>
              <Input
                type="number"
                min="0"
                step="0.01"
                placeholder="No limit"
                value={dailySpendLimit}
                onChange={(e) => setDailySpendLimit(e.target.value)}
                className="bg-surface border-uap-border font-mono"
              />
            </div>
            {account && account.daily_spend_limit !== null && (
              <p className="mt-2 text-xs text-text-muted">
                Current usage: ${account.daily_spend_used.toFixed(2)} /{" "}
                ${account.daily_spend_limit.toFixed(2)}
              </p>
            )}
          </CardContent>
        </Card>

        {/* Preferred connectors */}
        <Card className="border-uap-border bg-elevated">
          <CardHeader>
            <CardTitle className="text-base text-foreground">
              Preferred Connectors
            </CardTitle>
            <CardDescription className="text-text-muted">
              Map capability IDs to preferred connector IDs as a JSON object.
              Leave empty to use default routing.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <textarea
              value={preferredConnectors}
              onChange={(e) => setPreferredConnectors(e.target.value)}
              placeholder={'{\n  "capability-id": "connector-id"\n}'}
              rows={6}
              className={cn(
                "flex w-full max-w-lg rounded-md border border-uap-border bg-surface px-3 py-2",
                "font-mono text-sm text-foreground placeholder:text-text-muted",
                "focus-visible:outline-none focus-visible:ring-1 focus-visible:ring-ring",
                "resize-y"
              )}
            />
          </CardContent>
        </Card>

        {/* Save button */}
        <div className="flex justify-end">
          <Button
            type="submit"
            disabled={isSaving}
            className="bg-gateway hover:bg-gateway-dim"
          >
            {isSaving ? (
              <Loader2 className="h-4 w-4 animate-spin" />
            ) : (
              <Save className="h-4 w-4" />
            )}
            {isSaving ? "Saving..." : "Save Preferences"}
          </Button>
        </div>
      </form>
    </div>
  );
}
