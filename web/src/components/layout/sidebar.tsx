"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { cn } from "@/lib/utils";
import { Separator } from "@/components/ui/separator";
import {
  LayoutDashboard,
  ArrowLeftRight,
  Layers,
  Settings,
  Store,
} from "lucide-react";

interface NavItem {
  label: string;
  href: string;
  icon: React.ComponentType<{ className?: string }>;
}

const navItems: NavItem[] = [
  { label: "Overview", href: "/dashboard", icon: LayoutDashboard },
  { label: "Transactions", href: "/dashboard/transactions", icon: ArrowLeftRight },
  { label: "Compositions", href: "/dashboard/compositions", icon: Layers },
  { label: "Settings", href: "/dashboard/settings", icon: Settings },
  { label: "Marketplace", href: "/marketplace", icon: Store },
];

interface SidebarProps {
  className?: string;
  onNavigate?: () => void;
}

export function Sidebar({ className, onNavigate }: SidebarProps) {
  const pathname = usePathname();

  function isActive(href: string): boolean {
    if (href === "/dashboard") {
      return pathname === "/dashboard";
    }
    return pathname.startsWith(href);
  }

  return (
    <div
      className={cn(
        "flex h-full flex-col bg-surface border-r border-uap-border",
        className
      )}
    >
      {/* Logo */}
      <div className="flex h-16 items-center px-6">
        <Link href="/dashboard" className="flex items-center gap-2" onClick={onNavigate}>
          <span className="text-xl font-bold text-gradient">UAP</span>
          <span className="text-xs text-text-muted">Gateway</span>
        </Link>
      </div>

      <Separator className="bg-uap-border" />

      {/* Navigation */}
      <nav className="flex-1 space-y-1 px-3 py-4">
        {navItems.map((item) => {
          const active = isActive(item.href);
          const Icon = item.icon;
          return (
            <Link
              key={item.href}
              href={item.href}
              onClick={onNavigate}
              className={cn(
                "flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors",
                active
                  ? "border-l-2 border-gateway bg-gateway/10 text-gateway ml-0 pl-[10px]"
                  : "text-text-secondary hover:bg-elevated hover:text-foreground"
              )}
            >
              <Icon className={cn("h-4 w-4", active ? "text-gateway" : "text-text-muted")} />
              {item.label}
            </Link>
          );
        })}
      </nav>

      {/* Footer */}
      <div className="px-3 pb-4">
        <Separator className="mb-3 bg-uap-border" />
        <p className="px-3 text-xs text-text-muted">UAP v0.1.0</p>
      </div>
    </div>
  );
}
