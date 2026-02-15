"use client";

import { useEffect, useState, useCallback } from "react";
import { apiClient, ApiClientError } from "@/lib/api";
import { Composition, CompositionCreateRequest } from "@/lib/types";
import { cn, formatDate } from "@/lib/utils";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Label } from "@/components/ui/label";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogFooter,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  Layers,
  Plus,
  AlertCircle,
  Loader2,
  CheckCircle2,
} from "lucide-react";

interface CompositionListResponse {
  compositions: Composition[];
}

export default function CompositionsPage() {
  const [compositions, setCompositions] = useState<Composition[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Dialog state
  const [dialogOpen, setDialogOpen] = useState(false);
  const [isCreating, setIsCreating] = useState(false);
  const [createError, setCreateError] = useState<string | null>(null);
  const [createSuccess, setCreateSuccess] = useState<string | null>(null);

  // Form fields
  const [name, setName] = useState("");
  const [parentConnectorId, setParentConnectorId] = useState("");
  const [childConnectorId, setChildConnectorId] = useState("");

  const fetchCompositions = useCallback(async () => {
    setIsLoading(true);
    setError(null);

    try {
      const data = await apiClient.get<CompositionListResponse>(
        "/api/compositions"
      );
      setCompositions(data.compositions);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.detail);
      } else {
        setError("Failed to load compositions.");
      }
    } finally {
      setIsLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchCompositions();
  }, [fetchCompositions]);

  function resetForm() {
    setName("");
    setParentConnectorId("");
    setChildConnectorId("");
    setCreateError(null);
    setCreateSuccess(null);
  }

  async function handleCreate(e: React.FormEvent) {
    e.preventDefault();
    setCreateError(null);
    setCreateSuccess(null);

    if (!name.trim()) {
      setCreateError("Name is required.");
      return;
    }
    if (!parentConnectorId.trim()) {
      setCreateError("Parent connector ID is required.");
      return;
    }
    if (!childConnectorId.trim()) {
      setCreateError("Child connector ID is required.");
      return;
    }

    setIsCreating(true);

    try {
      const payload: CompositionCreateRequest = {
        name: name.trim(),
        parent_connector_id: parentConnectorId.trim(),
        child_connector_id: childConnectorId.trim(),
      };

      const created = await apiClient.post<Composition>(
        "/api/compositions",
        payload
      );

      setCompositions((prev) => [created, ...prev]);
      setCreateSuccess("Composition created successfully.");
      setName("");
      setParentConnectorId("");
      setChildConnectorId("");

      // Close dialog after a short delay
      setTimeout(() => {
        setDialogOpen(false);
        setCreateSuccess(null);
      }, 1500);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setCreateError(err.detail);
      } else {
        setCreateError("Failed to create composition.");
      }
    } finally {
      setIsCreating(false);
    }
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-foreground">Compositions</h2>
          <p className="text-sm text-text-secondary">
            Chain connectors together for complex workflows
          </p>
        </div>

        <Dialog
          open={dialogOpen}
          onOpenChange={(open) => {
            setDialogOpen(open);
            if (!open) resetForm();
          }}
        >
          <DialogTrigger asChild>
            <Button className="bg-gateway hover:bg-gateway-dim">
              <Plus className="h-4 w-4" />
              New Composition
            </Button>
          </DialogTrigger>
          <DialogContent className="bg-elevated border-uap-border">
            <DialogHeader>
              <DialogTitle className="text-foreground">
                Create Composition
              </DialogTitle>
              <DialogDescription className="text-text-muted">
                Define a new composition by chaining a parent connector to a
                child connector.
              </DialogDescription>
            </DialogHeader>

            <form onSubmit={handleCreate} className="space-y-4">
              <div className="space-y-2">
                <Label htmlFor="comp-name" className="text-text-secondary">
                  Name
                </Label>
                <Input
                  id="comp-name"
                  placeholder="My Composition"
                  value={name}
                  onChange={(e) => setName(e.target.value)}
                  className="bg-surface border-uap-border"
                  disabled={isCreating}
                />
              </div>

              <div className="space-y-2">
                <Label
                  htmlFor="parent-connector"
                  className="text-text-secondary"
                >
                  Parent Connector ID
                </Label>
                <Input
                  id="parent-connector"
                  placeholder="e.g., connector-abc-123"
                  value={parentConnectorId}
                  onChange={(e) => setParentConnectorId(e.target.value)}
                  className="bg-surface border-uap-border font-mono"
                  disabled={isCreating}
                />
              </div>

              <div className="space-y-2">
                <Label
                  htmlFor="child-connector"
                  className="text-text-secondary"
                >
                  Child Connector ID
                </Label>
                <Input
                  id="child-connector"
                  placeholder="e.g., connector-xyz-789"
                  value={childConnectorId}
                  onChange={(e) => setChildConnectorId(e.target.value)}
                  className="bg-surface border-uap-border font-mono"
                  disabled={isCreating}
                />
              </div>

              {createError && (
                <div className="flex items-start gap-2 rounded-lg border border-rose/30 bg-rose/10 p-3">
                  <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose" />
                  <p className="text-sm text-rose">{createError}</p>
                </div>
              )}

              {createSuccess && (
                <div className="flex items-start gap-2 rounded-lg border border-emerald/30 bg-emerald/10 p-3">
                  <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-emerald" />
                  <p className="text-sm text-emerald">{createSuccess}</p>
                </div>
              )}

              <DialogFooter>
                <Button
                  type="button"
                  variant="outline"
                  onClick={() => setDialogOpen(false)}
                  className="border-uap-border"
                  disabled={isCreating}
                >
                  Cancel
                </Button>
                <Button
                  type="submit"
                  disabled={isCreating}
                  className="bg-gateway hover:bg-gateway-dim"
                >
                  {isCreating ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <Plus className="h-4 w-4" />
                  )}
                  {isCreating ? "Creating..." : "Create"}
                </Button>
              </DialogFooter>
            </form>
          </DialogContent>
        </Dialog>
      </div>

      {error && (
        <div className="flex items-start gap-2 rounded-lg border border-rose/30 bg-rose/10 p-4">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose" />
          <p className="text-sm text-rose">{error}</p>
        </div>
      )}

      {/* Compositions list */}
      <Card className="border-uap-border bg-elevated">
        <CardContent className="p-0">
          {isLoading ? (
            <div className="flex items-center justify-center py-16">
              <Loader2 className="h-8 w-8 animate-spin text-gateway" />
            </div>
          ) : compositions.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-16 text-center">
              <Layers className="mb-3 h-8 w-8 text-text-muted" />
              <p className="text-sm text-text-secondary">
                No compositions yet
              </p>
              <p className="mt-1 text-xs text-text-muted">
                Create your first composition to chain connectors together.
              </p>
            </div>
          ) : (
            <div className="overflow-x-auto">
              <Table>
                <TableHeader>
                  <TableRow className="border-uap-border hover:bg-transparent">
                    <TableHead className="text-text-muted">Name</TableHead>
                    <TableHead className="text-text-muted">
                      Parent Connector
                    </TableHead>
                    <TableHead className="text-text-muted">
                      Child Connector
                    </TableHead>
                    <TableHead className="text-right text-text-muted">
                      Created
                    </TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {compositions.map((comp) => (
                    <TableRow
                      key={comp.id}
                      className="border-uap-border hover:bg-surface/50"
                    >
                      <TableCell className="text-sm font-medium text-foreground">
                        {comp.name}
                      </TableCell>
                      <TableCell className="font-mono text-sm text-text-secondary">
                        {comp.parent_connector_id}
                      </TableCell>
                      <TableCell className="font-mono text-sm text-text-secondary">
                        {comp.child_connector_id}
                      </TableCell>
                      <TableCell className="text-right text-xs text-text-secondary whitespace-nowrap">
                        {formatDate(comp.created_at)}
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
