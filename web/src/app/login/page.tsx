"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import { useAuth, AuthProvider } from "@/lib/auth";
import { apiClient, ApiClientError } from "@/lib/api";
import { AccountCreateResponse } from "@/lib/types";
import { cn, maskApiKey } from "@/lib/utils";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Input } from "@/components/ui/input";
import { Button } from "@/components/ui/button";
import { Label } from "@/components/ui/label";
import {
  KeyRound,
  UserPlus,
  AlertCircle,
  Copy,
  Check,
  Loader2,
} from "lucide-react";

function LoginForm() {
  const router = useRouter();
  const { login } = useAuth();

  const [apiKey, setApiKey] = useState("");
  const [email, setEmail] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  // Create account state
  const [createdKey, setCreatedKey] = useState<string | null>(null);
  const [copied, setCopied] = useState(false);

  async function handleLogin(e: React.FormEvent) {
    e.preventDefault();
    setError(null);

    if (!apiKey.trim()) {
      setError("Please enter your API key.");
      return;
    }

    setIsLoading(true);
    try {
      // Validate by attempting to fetch account info
      login(apiKey.trim());
      router.push("/dashboard");
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.detail);
      } else {
        setError("Failed to authenticate. Please check your API key.");
      }
    } finally {
      setIsLoading(false);
    }
  }

  async function handleCreateAccount(e: React.FormEvent) {
    e.preventDefault();
    setError(null);

    if (!email.trim()) {
      setError("Please enter your email address.");
      return;
    }

    setIsLoading(true);
    try {
      const response = await apiClient.post<AccountCreateResponse>(
        "/api/account",
        { email: email.trim() }
      );
      setCreatedKey(response.api_key);
    } catch (err) {
      if (err instanceof ApiClientError) {
        setError(err.detail);
      } else {
        setError("Failed to create account. Please try again.");
      }
    } finally {
      setIsLoading(false);
    }
  }

  function handleCopyKey() {
    if (createdKey) {
      navigator.clipboard.writeText(createdKey);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  }

  function handleUseCreatedKey() {
    if (createdKey) {
      login(createdKey);
      router.push("/dashboard");
    }
  }

  return (
    <div className="flex min-h-screen items-center justify-center bg-background p-4">
      <div className="w-full max-w-md">
        <div className="mb-8 text-center">
          <h1 className="text-3xl font-bold text-gradient">UAP</h1>
          <p className="mt-2 text-sm text-text-secondary">
            Universal Agent Protocol
          </p>
        </div>

        <Card className="border-uap-border bg-elevated">
          <CardHeader className="pb-4">
            <CardTitle className="text-center text-lg text-foreground">
              Welcome Back
            </CardTitle>
          </CardHeader>
          <CardContent>
            <Tabs defaultValue="login" className="w-full">
              <TabsList className="grid w-full grid-cols-2">
                <TabsTrigger value="login">Login</TabsTrigger>
                <TabsTrigger value="create">Create Account</TabsTrigger>
              </TabsList>

              <TabsContent value="login" className="mt-6">
                <form onSubmit={handleLogin} className="space-y-4">
                  <div className="space-y-2">
                    <Label htmlFor="api-key" className="text-text-secondary">
                      API Key
                    </Label>
                    <div className="relative">
                      <KeyRound className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-muted" />
                      <Input
                        id="api-key"
                        type="password"
                        placeholder="Enter your API key"
                        value={apiKey}
                        onChange={(e) => setApiKey(e.target.value)}
                        className="pl-10 bg-surface border-uap-border"
                        disabled={isLoading}
                      />
                    </div>
                  </div>

                  <Button
                    type="submit"
                    className="w-full bg-gateway hover:bg-gateway-dim"
                    disabled={isLoading}
                  >
                    {isLoading ? (
                      <Loader2 className="h-4 w-4 animate-spin" />
                    ) : (
                      "Sign In"
                    )}
                  </Button>
                </form>
              </TabsContent>

              <TabsContent value="create" className="mt-6">
                {createdKey ? (
                  <div className="space-y-4">
                    <div className="rounded-lg border border-emerald/30 bg-emerald/10 p-4">
                      <p className="mb-2 text-sm font-medium text-emerald">
                        Account created successfully!
                      </p>
                      <p className="mb-3 text-xs text-text-secondary">
                        Your API key:
                      </p>
                      <div className="flex items-center gap-2 rounded-md bg-surface p-3 border border-uap-border">
                        <code className="flex-1 break-all font-mono text-sm text-foreground">
                          {createdKey}
                        </code>
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={handleCopyKey}
                          className="h-8 w-8 shrink-0"
                        >
                          {copied ? (
                            <Check className="h-4 w-4 text-emerald" />
                          ) : (
                            <Copy className="h-4 w-4 text-text-muted" />
                          )}
                        </Button>
                      </div>
                    </div>

                    <div className="rounded-lg border border-amber/30 bg-amber/10 p-3">
                      <p className="text-xs text-amber">
                        Save your API key -- it will not be shown again.
                      </p>
                    </div>

                    <Button
                      onClick={handleUseCreatedKey}
                      className="w-full bg-gateway hover:bg-gateway-dim"
                    >
                      Continue to Dashboard
                    </Button>
                  </div>
                ) : (
                  <form onSubmit={handleCreateAccount} className="space-y-4">
                    <div className="space-y-2">
                      <Label htmlFor="email" className="text-text-secondary">
                        Email Address
                      </Label>
                      <div className="relative">
                        <UserPlus className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-text-muted" />
                        <Input
                          id="email"
                          type="email"
                          placeholder="you@example.com"
                          value={email}
                          onChange={(e) => setEmail(e.target.value)}
                          className="pl-10 bg-surface border-uap-border"
                          disabled={isLoading}
                        />
                      </div>
                    </div>

                    <Button
                      type="submit"
                      className="w-full bg-gateway hover:bg-gateway-dim"
                      disabled={isLoading}
                    >
                      {isLoading ? (
                        <Loader2 className="h-4 w-4 animate-spin" />
                      ) : (
                        "Create Account"
                      )}
                    </Button>
                  </form>
                )}
              </TabsContent>
            </Tabs>

            {error && (
              <div className="mt-4 flex items-start gap-2 rounded-lg border border-rose/30 bg-rose/10 p-3">
                <AlertCircle className="mt-0.5 h-4 w-4 shrink-0 text-rose" />
                <p className="text-sm text-rose">{error}</p>
              </div>
            )}
          </CardContent>
        </Card>

        <p className="mt-6 text-center text-xs text-text-muted">
          One API for every AI tool
        </p>
      </div>
    </div>
  );
}

export default function LoginPage() {
  return (
    <AuthProvider>
      <LoginForm />
    </AuthProvider>
  );
}
