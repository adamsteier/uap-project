import Link from "next/link";
import { Separator } from "@/components/ui/separator";

const footerLinks = [
  { label: "Docs", href: "/docs" },
  { label: "Marketplace", href: "/marketplace" },
  { label: "Partners", href: "/partners" },
  { label: "GitHub", href: "https://github.com/uap-project" },
];

export default function Footer() {
  return (
    <footer className="mx-auto max-w-6xl px-6">
      <Separator className="mb-8" />

      <div className="flex flex-col items-center gap-6 pb-12 sm:flex-row sm:justify-between">
        {/* Branding */}
        <div className="flex items-center gap-2">
          <span className="text-lg font-bold text-gradient">UAP</span>
          <span className="text-sm text-text-muted">
            Universal Agent Protocol
          </span>
        </div>

        {/* Navigation links */}
        <nav className="flex flex-wrap items-center justify-center gap-6">
          {footerLinks.map((link) => (
            <Link
              key={link.label}
              href={link.href}
              className="text-sm text-text-muted transition-colors hover:text-foreground"
            >
              {link.label}
            </Link>
          ))}
        </nav>
      </div>

      {/* Copyright */}
      <div className="border-t border-uap-border pb-8 pt-6 text-center">
        <p className="text-xs text-text-muted">
          &copy; {new Date().getFullYear()} UAP Project. All rights reserved.
        </p>
      </div>
    </footer>
  );
}
