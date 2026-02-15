"use client";

import { useState } from "react";
import { useAuth } from "@/lib/auth";
import { cn, maskApiKey } from "@/lib/utils";
import { Button } from "@/components/ui/button";
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuLabel,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from "@/components/ui/dropdown-menu";
import {
  Sheet,
  SheetContent,
  SheetTitle,
} from "@/components/ui/sheet";
import { Sidebar } from "@/components/layout/sidebar";
import {
  Menu,
  Eye,
  EyeOff,
  LogOut,
  User,
  ChevronDown,
} from "lucide-react";

interface TopbarProps {
  title?: string;
}

export function Topbar({ title = "Dashboard" }: TopbarProps) {
  const { apiKey, logout } = useAuth();
  const [showKey, setShowKey] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  const displayKey = apiKey
    ? showKey
      ? apiKey
      : maskApiKey(apiKey)
    : "No key";

  function handleLogout() {
    logout();
    window.location.href = "/login";
  }

  return (
    <>
      <header className="flex h-16 items-center justify-between border-b border-uap-border bg-surface px-4 md:px-6">
        {/* Left section */}
        <div className="flex items-center gap-3">
          {/* Mobile menu trigger */}
          <Button
            variant="ghost"
            size="icon"
            className="md:hidden text-text-secondary"
            onClick={() => setMobileOpen(true)}
          >
            <Menu className="h-5 w-5" />
            <span className="sr-only">Open menu</span>
          </Button>

          <h1 className="text-lg font-semibold text-foreground">{title}</h1>
        </div>

        {/* Right section */}
        <div className="flex items-center gap-3">
          {/* API Key display */}
          <div className="hidden items-center gap-1.5 sm:flex">
            <code className="rounded bg-elevated px-2 py-1 font-mono text-xs text-text-secondary border border-uap-border">
              {displayKey}
            </code>
            <Button
              variant="ghost"
              size="icon"
              className="h-7 w-7 text-text-muted"
              onClick={() => setShowKey(!showKey)}
            >
              {showKey ? (
                <EyeOff className="h-3.5 w-3.5" />
              ) : (
                <Eye className="h-3.5 w-3.5" />
              )}
              <span className="sr-only">
                {showKey ? "Hide API key" : "Show API key"}
              </span>
            </Button>
          </div>

          {/* Account dropdown */}
          <DropdownMenu>
            <DropdownMenuTrigger asChild>
              <Button variant="ghost" className="gap-2 text-text-secondary">
                <User className="h-4 w-4" />
                <span className="hidden text-sm sm:inline">Account</span>
                <ChevronDown className="h-3 w-3" />
              </Button>
            </DropdownMenuTrigger>
            <DropdownMenuContent
              align="end"
              className="w-56 bg-elevated border-uap-border"
            >
              <DropdownMenuLabel className="text-text-secondary">
                My Account
              </DropdownMenuLabel>
              <DropdownMenuSeparator className="bg-uap-border" />

              {/* Mobile-only key display */}
              <div className="px-2 py-1.5 sm:hidden">
                <p className="text-xs text-text-muted">API Key</p>
                <div className="flex items-center gap-1 mt-1">
                  <code className="font-mono text-xs text-text-secondary break-all">
                    {displayKey}
                  </code>
                  <Button
                    variant="ghost"
                    size="icon"
                    className="h-6 w-6 shrink-0 text-text-muted"
                    onClick={() => setShowKey(!showKey)}
                  >
                    {showKey ? (
                      <EyeOff className="h-3 w-3" />
                    ) : (
                      <Eye className="h-3 w-3" />
                    )}
                  </Button>
                </div>
              </div>

              <DropdownMenuSeparator className="bg-uap-border sm:hidden" />

              <DropdownMenuItem
                onClick={handleLogout}
                className="text-rose cursor-pointer focus:text-rose"
              >
                <LogOut className="h-4 w-4" />
                Logout
              </DropdownMenuItem>
            </DropdownMenuContent>
          </DropdownMenu>
        </div>
      </header>

      {/* Mobile sidebar sheet */}
      <Sheet open={mobileOpen} onOpenChange={setMobileOpen}>
        <SheetContent side="left" className="w-64 p-0 bg-surface border-uap-border">
          <SheetTitle className="sr-only">Navigation</SheetTitle>
          <Sidebar onNavigate={() => setMobileOpen(false)} />
        </SheetContent>
      </Sheet>
    </>
  );
}
