import { Badge } from "@/components/ui/badge";
import { cn, formatPrice, formatLatency } from "@/lib/utils";
import {
  MessageSquare,
  Image,
  Code2,
  Search,
  Languages,
  Mic,
} from "lucide-react";

interface DemoCapability {
  name: string;
  slug: string;
  category: string;
  connector_count: number;
  price_min: number;
  price_max: number;
  latency_min: number;
  latency_max: number;
  icon: React.ComponentType<{ className?: string }>;
}

const capabilities: DemoCapability[] = [
  {
    name: "Text Generation",
    slug: "text-generation",
    category: "Language",
    connector_count: 14,
    price_min: 0.0002,
    price_max: 0.012,
    latency_min: 120,
    latency_max: 850,
    icon: MessageSquare,
  },
  {
    name: "Image Generation",
    slug: "image-generation",
    category: "Vision",
    connector_count: 8,
    price_min: 0.01,
    price_max: 0.08,
    latency_min: 1200,
    latency_max: 8500,
    icon: Image,
  },
  {
    name: "Code Completion",
    slug: "code-completion",
    category: "Language",
    connector_count: 6,
    price_min: 0.0003,
    price_max: 0.015,
    latency_min: 80,
    latency_max: 600,
    icon: Code2,
  },
  {
    name: "Web Search",
    slug: "web-search",
    category: "Search",
    connector_count: 5,
    price_min: 0.005,
    price_max: 0.02,
    latency_min: 200,
    latency_max: 1500,
    icon: Search,
  },
  {
    name: "Translation",
    slug: "translation",
    category: "Language",
    connector_count: 9,
    price_min: 0.0001,
    price_max: 0.005,
    latency_min: 60,
    latency_max: 400,
    icon: Languages,
  },
  {
    name: "Speech to Text",
    slug: "speech-to-text",
    category: "Audio",
    connector_count: 4,
    price_min: 0.006,
    price_max: 0.03,
    latency_min: 300,
    latency_max: 2000,
    icon: Mic,
  },
];

const categoryColors: Record<string, string> = {
  Language: "bg-gateway/15 text-gateway border-gateway/30",
  Vision: "bg-cyan/15 text-cyan border-cyan/30",
  Search: "bg-emerald/15 text-emerald border-emerald/30",
  Audio: "bg-amber/15 text-amber border-amber/30",
};

export default function Capabilities() {
  return (
    <section className="mx-auto max-w-6xl px-6 py-24">
      {/* Section heading */}
      <div className="mb-16 text-center">
        <h2 className="text-3xl font-bold tracking-tight sm:text-4xl">
          <span className="text-gradient">Live Capabilities</span>
        </h2>
        <p className="mx-auto mt-4 max-w-xl text-text-secondary">
          Explore the AI capabilities available through the Universal Agent
          Protocol.
        </p>
      </div>

      {/* Capability grid */}
      <div className="grid grid-cols-1 gap-6 sm:grid-cols-2 lg:grid-cols-3">
        {capabilities.map((cap) => (
          <CapabilityCard key={cap.slug} capability={cap} />
        ))}
      </div>
    </section>
  );
}

function CapabilityCard({ capability }: { capability: DemoCapability }) {
  const Icon = capability.icon;

  return (
    <div
      className={cn(
        "group rounded-xl border border-uap-border bg-elevated p-6",
        "transition-all duration-300 glow-blue-hover",
        "hover:-translate-y-1"
      )}
    >
      {/* Header row */}
      <div className="mb-4 flex items-start justify-between">
        <div className="flex items-center gap-3">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-gateway/10">
            <Icon className="h-4 w-4 text-gateway" />
          </div>
          <h3 className="text-base font-semibold text-foreground">
            {capability.name}
          </h3>
        </div>
        <Badge
          className={cn(
            "text-[11px] font-medium",
            categoryColors[capability.category] ?? "bg-secondary text-foreground"
          )}
        >
          {capability.category}
        </Badge>
      </div>

      {/* Stats */}
      <div className="space-y-3">
        <div className="flex items-center justify-between text-sm">
          <span className="text-text-muted">Connectors</span>
          <span className="font-mono text-foreground">
            {capability.connector_count}
          </span>
        </div>
        <div className="flex items-center justify-between text-sm">
          <span className="text-text-muted">Price Range</span>
          <span className="font-mono text-foreground">
            {formatPrice(capability.price_min)} &ndash;{" "}
            {formatPrice(capability.price_max)}
          </span>
        </div>
        <div className="flex items-center justify-between text-sm">
          <span className="text-text-muted">Latency</span>
          <span className="font-mono text-foreground">
            {formatLatency(capability.latency_min)} &ndash;{" "}
            {formatLatency(capability.latency_max)}
          </span>
        </div>
      </div>
    </div>
  );
}
