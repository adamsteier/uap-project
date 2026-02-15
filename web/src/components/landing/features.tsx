import { Zap, DollarSign, Store, Shield } from "lucide-react";
import { cn } from "@/lib/utils";

interface Feature {
  icon: React.ComponentType<{ className?: string }>;
  title: string;
  description: string;
}

const features: Feature[] = [
  {
    icon: Zap,
    title: "Smart Routing",
    description:
      "Automatically route to the fastest, cheapest, or most reliable connector for any capability.",
  },
  {
    icon: DollarSign,
    title: "Pay-Per-Call",
    description:
      "Only pay for what you use. Transparent pricing with no hidden fees or commitments.",
  },
  {
    icon: Store,
    title: "Connector Marketplace",
    description:
      "Browse, compare, and discover connectors from partners worldwide.",
  },
  {
    icon: Shield,
    title: "Enterprise SLA",
    description:
      "Gold, Silver, and Bronze SLA tiers with uptime guarantees and penalty credits.",
  },
];

export default function Features() {
  return (
    <section className="mx-auto max-w-6xl px-6 py-24">
      {/* Section heading */}
      <div className="mb-16 text-center">
        <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">
          <span className="text-gradient">Why UAP?</span>
        </h2>
        <p className="mx-auto mt-4 max-w-xl text-text-secondary">
          Everything you need to integrate AI capabilities into your products,
          without the complexity.
        </p>
      </div>

      {/* Feature grid */}
      <div className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-4">
        {features.map((feature) => (
          <FeatureCard key={feature.title} feature={feature} />
        ))}
      </div>
    </section>
  );
}

function FeatureCard({ feature }: { feature: Feature }) {
  const Icon = feature.icon;

  return (
    <div
      className={cn(
        "group rounded-xl border border-uap-border bg-elevated p-6",
        "transition-all duration-300 glow-blue-hover",
        "hover:-translate-y-1"
      )}
    >
      <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-lg bg-gateway/10">
        <Icon className="h-5 w-5 text-gateway" />
      </div>
      <h3 className="mb-2 text-lg font-semibold text-foreground">
        {feature.title}
      </h3>
      <p className="text-sm leading-relaxed text-text-secondary">
        {feature.description}
      </p>
    </div>
  );
}
