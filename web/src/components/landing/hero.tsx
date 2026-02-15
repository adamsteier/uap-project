"use client";

import Link from "next/link";
import { ArrowRight, Zap } from "lucide-react";
import { Button } from "@/components/ui/button";

export default function Hero() {
  return (
    <section className="relative min-h-[85vh] flex items-center justify-center overflow-hidden">
      {/* Dot grid background */}
      <div className="absolute inset-0 dot-grid opacity-40" />

      {/* Radial fade overlay so the dots fade toward edges */}
      <div className="absolute inset-0 bg-[radial-gradient(ellipse_at_center,transparent_30%,hsl(var(--background))_75%)]" />

      <div className="relative z-10 mx-auto max-w-4xl px-6 py-24 text-center sm:py-32">
        {/* Pill badge */}
        <div className="mb-8 inline-flex items-center gap-2 rounded-full border border-uap-border bg-elevated px-4 py-1.5 text-sm text-text-secondary">
          <Zap className="h-4 w-4 text-gateway" />
          <span>Universal Agent Protocol</span>
        </div>

        {/* Heading */}
        <h1 className="text-4xl font-bold leading-tight tracking-tight sm:text-5xl md:text-6xl lg:text-7xl">
          <span className="text-gradient">One API</span>{" "}
          <span className="text-foreground">for Every AI Tool</span>
        </h1>

        {/* Subtitle */}
        <p className="mx-auto mt-6 max-w-2xl text-lg leading-relaxed text-text-secondary sm:text-xl">
          Smart routing, pay-per-call pricing, and a marketplace of connectors
          for every AI capability.
        </p>

        {/* CTA buttons */}
        <div className="mt-10 flex flex-col items-center gap-4 sm:flex-row sm:justify-center">
          <Button
            asChild
            size="lg"
            className="bg-gradient-brand text-white shadow-lg hover:bg-gradient-brand-hover hover:shadow-gateway/25 transition-all duration-300"
          >
            <Link href="/login">
              Get Started
              <ArrowRight className="ml-1 h-4 w-4" />
            </Link>
          </Button>

          <Button asChild variant="outline" size="lg">
            <Link href="/docs">View Docs</Link>
          </Button>
        </div>

        {/* Subtle stats row */}
        <div className="mt-16 flex flex-col items-center justify-center gap-8 text-sm text-text-muted sm:flex-row sm:gap-12">
          <div className="flex items-center gap-2">
            <span className="inline-block h-2 w-2 rounded-full bg-emerald" />
            <span className="font-mono">99.9% Uptime</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="inline-block h-2 w-2 rounded-full bg-gateway" />
            <span className="font-mono">50+ Connectors</span>
          </div>
          <div className="flex items-center gap-2">
            <span className="inline-block h-2 w-2 rounded-full bg-cyan" />
            <span className="font-mono">&lt;200ms Latency</span>
          </div>
        </div>
      </div>
    </section>
  );
}
