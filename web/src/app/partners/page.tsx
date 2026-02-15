"use client";

import { useState } from "react";
import Link from "next/link";
import { apiClient, ApiClientError } from "@/lib/api";
import { PartnerRegisterRequest, PartnerRegisterResponse } from "@/lib/types";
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
import { Separator } from "@/components/ui/separator";
import {
  Building2,
  Globe,
  Mail,
  FileText,
  ArrowRight,
  Copy,
  Check,
  AlertCircle,
  Loader2,
  ShieldCheck,
  Zap,
  DollarSign,
} from "lucide-react";

export default function PartnersPage() {
  const [form, setForm] = useState<PartnerRegisterRequest>({
    company_name: "",
    domain: "",
    contact_email: "",
    description: "",
  });
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<PartnerRegisterResponse | null>(null);
  const [copiedField, setCopiedField] = useState<string | null>(null);

  function handleChange(
    e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>
  ) {
    setForm((prev) => ({ ...prev, [e.target.name]: e.target.value }));
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);

    if (!form.company_name.trim()) {
      setError("Company name is required.");
      return;
    }
    if (!form.domain.trim()) {
      setError("Domain is required.");
      return;
    }
    if (!form.contact_email.trim()) {
      setError("Contact email is required.");
      return;
    }

    setIsLoading(true);
    try {
      const response = await apiClient.post<PartnerRegisterResponse>(
        "/api/partners/register",
        form
      );
      setResult(response);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.detail);
      } else {
        setError("Failed to register. Please try again.");
      }
    } finally {
      setIsLoading(false);
    }
  }

  function handleCopy(value: string, field: string) {
    navigator.clipboard.writeText(value);
    setCopiedField(field);
    setTimeout(() => setCopiedField(null), 2000);
  }

  return (
    <main className="min-h-screen bg-background">
      {/* Header */}
      <div className="mx-auto max-w-4xl px-6 pt-16 pb-8 text-center">
        <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-uap-border bg-elevated px-4 py-1.5 text-sm text-text-secondary">
          <Building2 className="h-4 w-4 text-gateway" />
          <span>Partner Program</span>
        </div>

        <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
          <span className="text-gradient">Become a Partner</span>
        </h1>
        <p className="mx-auto mt-4 max-w-2xl text-lg text-text-secondary leading-relaxed">
          Join the BYOC (Bring Your Own Connector) program. Build and publish
          connectors to the UAP marketplace, earn revenue on every call, and
          reach thousands of AI agents.
        </p>
      </div>

      {/* Benefits row */}
      <div className="mx-auto max-w-4xl px-6 pb-12">
        <div className="grid gap-4 sm:grid-cols-3">
          <div className="rounded-lg border border-uap-border bg-surface p-5 text-center">
            <DollarSign className="mx-auto mb-3 h-8 w-8 text-emerald" />
            <h3 className="text-sm font-semibold text-foreground">
              Revenue Share
            </h3>
            <p className="mt-1 text-xs text-text-muted">
              Earn on every API call routed to your connectors
            </p>
          </div>
          <div className="rounded-lg border border-uap-border bg-surface p-5 text-center">
            <Zap className="mx-auto mb-3 h-8 w-8 text-gateway" />
            <h3 className="text-sm font-semibold text-foreground">
              Instant Distribution
            </h3>
            <p className="mt-1 text-xs text-text-muted">
              Your connector is available to all UAP agents immediately
            </p>
          </div>
          <div className="rounded-lg border border-uap-border bg-surface p-5 text-center">
            <ShieldCheck className="mx-auto mb-3 h-8 w-8 text-cyan" />
            <h3 className="text-sm font-semibold text-foreground">
              SLA Monitoring
            </h3>
            <p className="mt-1 text-xs text-text-muted">
              Built-in uptime, latency, and reliability tracking
            </p>
          </div>
        </div>
      </div>

      <Separator className="mx-auto max-w-4xl" />

      {/* Registration form / Success state */}
      <div className="mx-auto max-w-xl px-6 py-12">
        {result ? (
          <div className="space-y-6">
            <Card className="border-uap-border bg-elevated">
              <CardHeader>
                <CardTitle className="text-lg text-foreground">
                  Registration Successful
                </CardTitle>
                <CardDescription className="text-text-secondary">
                  Your partner account has been created. Here are your
                  credentials.
                </CardDescription>
              </CardHeader>
              <CardContent className="space-y-4">
                {/* Partner ID */}
                <div className="space-y-1.5">
                  <Label className="text-xs text-text-muted">Partner ID</Label>
                  <div className="flex items-center gap-2 rounded-md border border-uap-border bg-surface p-3">
                    <code className="flex-1 break-all font-mono text-sm text-foreground">
                      {result.partner_id}
                    </code>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-8 w-8 shrink-0"
                      onClick={() =>
                        handleCopy(result.partner_id, "partner_id")
                      }
                    >
                      {copiedField === "partner_id" ? (
                        <Check className="h-4 w-4 text-emerald" />
                      ) : (
                        <Copy className="h-4 w-4 text-text-muted" />
                      )}
                    </Button>
                  </div>
                </div>

                {/* API Key */}
                <div className="space-y-1.5">
                  <Label className="text-xs text-text-muted">API Key</Label>
                  <div className="flex items-center gap-2 rounded-md border border-uap-border bg-surface p-3">
                    <code className="flex-1 break-all font-mono text-sm text-foreground">
                      {result.api_key}
                    </code>
                    <Button
                      variant="ghost"
                      size="icon"
                      className="h-8 w-8 shrink-0"
                      onClick={() => handleCopy(result.api_key, "api_key")}
                    >
                      {copiedField === "api_key" ? (
                        <Check className="h-4 w-4 text-emerald" />
                      ) : (
                        <Copy className="h-4 w-4 text-text-muted" />
                      )}
                    </Button>
                  </div>
                </div>

                {/* Warning */}
                <div className="rounded-lg border border-amber/30 bg-amber/10 p-3">
                  <p className="text-xs text-amber">
                    Save your partner credentials -- they won&apos;t be shown
                    again.
                  </p>
                </div>
              </CardContent>
            </Card>

            <Button asChild className="w-full bg-gateway hover:bg-gateway-dim">
              <Link href="/partners/dashboard">
                Go to Dashboard
                <ArrowRight className="ml-2 h-4 w-4" />
              </Link>
            </Button>
          </div>
        ) : (
          <Card className="border-uap-border bg-elevated">
            <CardHeader>
              <CardTitle className="text-lg text-foreground">
                Register Your Organization
              </CardTitle>
              <CardDescription className="text-text-secondary">
                Fill in your details to get started as a UAP partner.
              </CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmit} className="space-y-5">
                {/* Company Name */}
                <div className="space-y-2">
                  <Label htmlFor="company_name" className="text-text-secondary">
                    Company Name
                  </Label>
                  <div className="relative">
                    <Building2 className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-muted" />
                    <Input
                      id="company_name"
                      name="company_name"
                      placeholder="Acme AI Inc."
                      value={form.company_name}
                      onChange={handleChange}
                      className="pl-10 bg-surface border-uap-border"
                      disabled={isLoading}
                    />
                  </div>
                </div>

                {/* Domain */}
                <div className="space-y-2">
                  <Label htmlFor="domain" className="text-text-secondary">
                    Domain
                  </Label>
                  <div className="relative">
                    <Globe className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-muted" />
                    <Input
                      id="domain"
                      name="domain"
                      placeholder="acme-ai.com"
                      value={form.domain}
                      onChange={handleChange}
                      className="pl-10 bg-surface border-uap-border"
                      disabled={isLoading}
                    />
                  </div>
                </div>

                {/* Contact Email */}
                <div className="space-y-2">
                  <Label
                    htmlFor="contact_email"
                    className="text-text-secondary"
                  >
                    Contact Email
                  </Label>
                  <div className="relative">
                    <Mail className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-muted" />
                    <Input
                      id="contact_email"
                      name="contact_email"
                      type="email"
                      placeholder="partners@acme-ai.com"
                      value={form.contact_email}
                      onChange={handleChange}
                      className="pl-10 bg-surface border-uap-border"
                      disabled={isLoading}
                    />
                  </div>
                </div>

                {/* Description */}
                <div className="space-y-2">
                  <Label htmlFor="description" className="text-text-secondary">
                    Description
                  </Label>
                  <div className="relative">
                    <FileText className="absolute left-3 top-3 h-4 w-4 text-text-muted" />
                    <textarea
                      id="description"
                      name="description"
                      rows={4}
                      placeholder="Tell us about the connectors you plan to build..."
                      value={form.description}
                      onChange={handleChange}
                      className="w-full rounded-md border border-uap-border bg-surface pl-10 pr-3 py-2 text-sm text-foreground placeholder:text-text-muted focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2 focus:ring-offset-background disabled:cursor-not-allowed disabled:opacity-50"
                      disabled={isLoading}
                    />
                  </div>
                </div>

                {/* Error */}
                {error && (
                  <div className="flex items-start gap-2 rounded-lg border border-rose/30 bg-rose/10 p-3">
                    <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose" />
                    <p className="text-sm text-rose">{error}</p>
                  </div>
                )}

                {/* Submit */}
                <Button
                  type="submit"
                  className="w-full bg-gradient-brand text-white hover:bg-gradient-brand-hover"
                  disabled={isLoading}
                >
                  {isLoading ? (
                    <Loader2 className="h-4 w-4 animate-spin" />
                  ) : (
                    <>
                      Register as Partner
                      <ArrowRight className="ml-2 h-4 w-4" />
                    </>
                  )}
                </Button>
              </form>
            </CardContent>
          </Card>
        )}
      </div>
    </main>
  );
}
