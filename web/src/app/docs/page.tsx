import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { Badge } from "@/components/ui/badge";
import { Separator } from "@/components/ui/separator";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "@/components/ui/table";
import {
  BookOpen,
  Code2,
  FileCode,
  Rocket,
  Terminal,
  ShoppingBag,
} from "lucide-react";

function CodeBlock({ children }: { children: string }) {
  return (
    <pre className="overflow-x-auto rounded-lg border border-uap-border bg-elevated p-4 text-sm">
      <code className="font-mono text-text-secondary">{children}</code>
    </pre>
  );
}

function MethodBadge({ method }: { method: string }) {
  switch (method) {
    case "POST":
      return (
        <Badge className="border-gateway/30 bg-gateway/10 text-gateway font-mono text-xs">
          POST
        </Badge>
      );
    case "GET":
      return (
        <Badge className="border-emerald/30 bg-emerald/10 text-emerald font-mono text-xs">
          GET
        </Badge>
      );
    case "PUT":
      return (
        <Badge className="border-amber/30 bg-amber/10 text-amber font-mono text-xs">
          PUT
        </Badge>
      );
    case "DELETE":
      return (
        <Badge className="border-rose/30 bg-rose/10 text-rose font-mono text-xs">
          DELETE
        </Badge>
      );
    default:
      return (
        <Badge className="border-uap-border bg-surface text-text-secondary font-mono text-xs">
          {method}
        </Badge>
      );
  }
}

interface Endpoint {
  method: string;
  path: string;
  description: string;
}

interface EndpointSection {
  title: string;
  endpoints: Endpoint[];
}

const apiSections: EndpointSection[] = [
  {
    title: "Core",
    endpoints: [
      {
        method: "POST",
        path: "/api/execute",
        description:
          "Execute a tool call. The gateway routes to the best connector based on your preferences.",
      },
    ],
  },
  {
    title: "Capabilities",
    endpoints: [
      {
        method: "GET",
        path: "/api/capabilities",
        description:
          "List all available capabilities with pricing and latency ranges.",
      },
      {
        method: "GET",
        path: "/api/capabilities/{id}/connectors",
        description:
          "List connectors for a specific capability with benchmarks.",
      },
    ],
  },
  {
    title: "Account",
    endpoints: [
      {
        method: "POST",
        path: "/api/account",
        description: "Create a new account and receive an API key.",
      },
      {
        method: "GET",
        path: "/api/account",
        description:
          "Get your account details, trust tier, spend limits, and payment methods.",
      },
      {
        method: "PUT",
        path: "/api/account/preferences",
        description:
          "Update routing strategy, spend limits, and preferred connectors.",
      },
    ],
  },
  {
    title: "Transactions",
    endpoints: [
      {
        method: "GET",
        path: "/api/transactions",
        description:
          "List your transaction history with filtering and pagination.",
      },
    ],
  },
  {
    title: "Marketplace",
    endpoints: [
      {
        method: "GET",
        path: "/api/marketplace",
        description:
          "Browse all marketplace connectors with search, filtering, and sorting.",
      },
      {
        method: "POST",
        path: "/api/marketplace/connectors/{id}/ratings",
        description:
          "Submit a rating and optional review for a marketplace connector.",
      },
    ],
  },
  {
    title: "Partners",
    endpoints: [
      {
        method: "POST",
        path: "/api/partners/register",
        description:
          "Register as a partner in the BYOC program to publish connectors.",
      },
      {
        method: "POST",
        path: "/api/partners/{id}/connectors",
        description:
          "Submit a new connector for review and marketplace listing.",
      },
      {
        method: "GET",
        path: "/api/partners/{id}/dashboard",
        description:
          "View partner dashboard with connector stats, revenue, and payouts.",
      },
      {
        method: "GET",
        path: "/api/partners/{id}/settlements",
        description: "List settlement history with payment status.",
      },
    ],
  },
  {
    title: "Compositions",
    endpoints: [
      {
        method: "POST",
        path: "/api/compositions",
        description: "Create a composition chaining two connectors together.",
      },
      {
        method: "POST",
        path: "/api/compositions/{id}/execute",
        description:
          "Execute a composition, running the parent then the child connector.",
      },
    ],
  },
  {
    title: "Enterprise",
    endpoints: [
      {
        method: "GET",
        path: "/api/connectors/{id}/sla",
        description:
          "Get SLA details for a connector including uptime guarantee and latency caps.",
      },
      {
        method: "GET",
        path: "/api/enterprise/audit-export",
        description:
          "Export audit logs for compliance. Supports date range filtering.",
      },
    ],
  },
];

export default function DocsPage() {
  return (
    <main className="min-h-screen bg-background">
      {/* Header */}
      <div className="mx-auto max-w-5xl px-6 pt-16 pb-8">
        <div className="mb-6 inline-flex items-center gap-2 rounded-full border border-uap-border bg-elevated px-4 py-1.5 text-sm text-text-secondary">
          <BookOpen className="h-4 w-4 text-gateway" />
          <span>Developer Docs</span>
        </div>

        <h1 className="text-4xl font-bold tracking-tight sm:text-5xl">
          <span className="text-gradient">Documentation</span>
        </h1>
        <p className="mt-4 max-w-2xl text-lg text-text-secondary leading-relaxed">
          Everything you need to integrate with the Universal Agent Protocol.
          From your first API call to building production workflows.
        </p>
      </div>

      <Separator className="mx-auto max-w-5xl" />

      {/* Tabbed Content */}
      <div className="mx-auto max-w-5xl px-6 py-10">
        <Tabs defaultValue="getting-started" className="w-full">
          <TabsList className="grid w-full grid-cols-3 bg-surface">
            <TabsTrigger
              value="getting-started"
              className="data-[state=active]:bg-elevated"
            >
              <Rocket className="mr-2 h-4 w-4" />
              Getting Started
            </TabsTrigger>
            <TabsTrigger
              value="api-reference"
              className="data-[state=active]:bg-elevated"
            >
              <Code2 className="mr-2 h-4 w-4" />
              API Reference
            </TabsTrigger>
            <TabsTrigger
              value="examples"
              className="data-[state=active]:bg-elevated"
            >
              <FileCode className="mr-2 h-4 w-4" />
              Examples
            </TabsTrigger>
          </TabsList>

          {/* Getting Started Tab */}
          <TabsContent value="getting-started" className="mt-8">
            <div className="space-y-12">
              {/* Step 1 */}
              <div className="space-y-4">
                <div className="flex items-start gap-4">
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-gateway/10 text-sm font-bold text-gateway">
                    1
                  </div>
                  <div className="space-y-3 flex-1">
                    <h3 className="text-xl font-semibold text-foreground">
                      Create an Account
                    </h3>
                    <p className="text-text-secondary leading-relaxed">
                      Sign up to get your API key. The key is used to
                      authenticate all requests and track your usage, billing,
                      and routing preferences.
                    </p>
                    <CodeBlock>
{`curl -X POST https://api.uap.dev/api/account \\
  -H "Content-Type: application/json" \\
  -d '{
    "email": "you@example.com"
  }'

# Response:
# {
#   "account_id": "acc_a1b2c3d4",
#   "api_key": "uap_sk_live_...",
#   "trust_tier": 1,
#   "created_at": "2026-02-14T00:00:00Z"
# }`}
                    </CodeBlock>
                  </div>
                </div>
              </div>

              {/* Step 2 */}
              <div className="space-y-4">
                <div className="flex items-start gap-4">
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-gateway/10 text-sm font-bold text-gateway">
                    2
                  </div>
                  <div className="space-y-3 flex-1">
                    <h3 className="text-xl font-semibold text-foreground">
                      Execute a Tool Call
                    </h3>
                    <p className="text-text-secondary leading-relaxed">
                      Send a request to the{" "}
                      <code className="rounded bg-elevated px-1.5 py-0.5 font-mono text-sm text-cyan">
                        /api/execute
                      </code>{" "}
                      endpoint. The gateway automatically routes your call to the
                      best available connector based on your account preferences,
                      cost, and latency.
                    </p>
                    <CodeBlock>
{`curl -X POST https://api.uap.dev/api/execute \\
  -H "Content-Type: application/json" \\
  -H "X-API-Key: uap_sk_live_..." \\
  -d '{
    "capability": "web_search",
    "input": {
      "query": "latest AI research papers 2026"
    },
    "payment": {
      "method": "stripe",
      "max_cost_usd": 0.05
    }
  }'`}
                    </CodeBlock>
                  </div>
                </div>
              </div>

              {/* Step 3 */}
              <div className="space-y-4">
                <div className="flex items-start gap-4">
                  <div className="flex h-8 w-8 shrink-0 items-center justify-center rounded-full bg-gateway/10 text-sm font-bold text-gateway">
                    3
                  </div>
                  <div className="space-y-3 flex-1">
                    <h3 className="text-xl font-semibold text-foreground">
                      Browse the Marketplace
                    </h3>
                    <p className="text-text-secondary leading-relaxed">
                      Discover available connectors, compare pricing and
                      performance, and pin your preferred providers. The
                      marketplace exposes health status, SLA tiers, and
                      community ratings for every connector.
                    </p>
                    <CodeBlock>
{`curl -X GET "https://api.uap.dev/api/marketplace?category=search&sort_by=rating" \\
  -H "X-API-Key: uap_sk_live_..."

# Response includes connectors with:
# - cost_per_call, avg_latency_ms, uptime_30d
# - health_status, sla_tier, rating_avg
# - provider, capability, version`}
                    </CodeBlock>
                  </div>
                </div>
              </div>

              {/* Next Steps */}
              <div className="rounded-lg border border-uap-border bg-surface p-6">
                <h3 className="mb-2 text-lg font-semibold text-foreground">
                  Next Steps
                </h3>
                <ul className="space-y-2 text-sm text-text-secondary">
                  <li className="flex items-center gap-2">
                    <Terminal className="h-4 w-4 text-gateway" />
                    Explore the full API Reference tab for all endpoints
                  </li>
                  <li className="flex items-center gap-2">
                    <FileCode className="h-4 w-4 text-cyan" />
                    Check the Examples tab for JavaScript integration patterns
                  </li>
                  <li className="flex items-center gap-2">
                    <ShoppingBag className="h-4 w-4 text-emerald" />
                    Visit the Marketplace to discover connectors
                  </li>
                </ul>
              </div>
            </div>
          </TabsContent>

          {/* API Reference Tab */}
          <TabsContent value="api-reference" className="mt-8">
            <div className="space-y-8">
              <div>
                <h2 className="text-2xl font-semibold text-foreground">
                  API Reference
                </h2>
                <p className="mt-2 text-text-secondary">
                  All endpoints use JSON request/response bodies. Authenticated
                  endpoints require the{" "}
                  <code className="rounded bg-elevated px-1.5 py-0.5 font-mono text-sm text-cyan">
                    X-API-Key
                  </code>{" "}
                  header.
                </p>
              </div>

              {apiSections.map((section) => (
                <div key={section.title}>
                  <h3 className="mb-3 text-lg font-semibold text-foreground">
                    {section.title}
                  </h3>
                  <div className="rounded-lg border border-uap-border bg-surface overflow-hidden">
                    <Table>
                      <TableHeader>
                        <TableRow className="border-uap-border hover:bg-transparent">
                          <TableHead className="w-20 text-text-muted">
                            Method
                          </TableHead>
                          <TableHead className="text-text-muted">
                            Endpoint
                          </TableHead>
                          <TableHead className="text-text-muted hidden sm:table-cell">
                            Description
                          </TableHead>
                        </TableRow>
                      </TableHeader>
                      <TableBody>
                        {section.endpoints.map((endpoint) => (
                          <TableRow
                            key={`${endpoint.method}-${endpoint.path}`}
                            className="border-uap-border"
                          >
                            <TableCell>
                              <MethodBadge method={endpoint.method} />
                            </TableCell>
                            <TableCell className="font-mono text-sm text-foreground">
                              {endpoint.path}
                            </TableCell>
                            <TableCell className="text-sm text-text-secondary hidden sm:table-cell">
                              {endpoint.description}
                            </TableCell>
                          </TableRow>
                        ))}
                      </TableBody>
                    </Table>
                  </div>
                </div>
              ))}
            </div>
          </TabsContent>

          {/* Examples Tab */}
          <TabsContent value="examples" className="mt-8">
            <div className="space-y-10">
              <div>
                <h2 className="text-2xl font-semibold text-foreground">
                  Code Examples
                </h2>
                <p className="mt-2 text-text-secondary">
                  Copy-paste ready examples using JavaScript{" "}
                  <code className="rounded bg-elevated px-1.5 py-0.5 font-mono text-sm text-cyan">
                    fetch
                  </code>
                  . All examples assume a base URL of{" "}
                  <code className="rounded bg-elevated px-1.5 py-0.5 font-mono text-sm text-cyan">
                    https://api.uap.dev
                  </code>
                  .
                </p>
              </div>

              {/* Example 1 */}
              <div className="space-y-3">
                <h3 className="text-lg font-semibold text-foreground">
                  1. Create an Account
                </h3>
                <p className="text-sm text-text-secondary">
                  Register a new account and store the returned API key for
                  subsequent requests.
                </p>
                <CodeBlock>
{`const response = await fetch("https://api.uap.dev/api/account", {
  method: "POST",
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify({
    email: "developer@example.com",
    display_name: "My AI Agent",
  }),
});

const { account_id, api_key } = await response.json();

// Store the API key securely
// api_key: "uap_sk_live_..."
console.log("Account created:", account_id);`}
                </CodeBlock>
              </div>

              {/* Example 2 */}
              <div className="space-y-3">
                <h3 className="text-lg font-semibold text-foreground">
                  2. Execute a Tool Call with Payment
                </h3>
                <p className="text-sm text-text-secondary">
                  Send a tool call to the gateway. Include a payment method and
                  optional max cost to control spending.
                </p>
                <CodeBlock>
{`const API_KEY = "uap_sk_live_...";

const result = await fetch("https://api.uap.dev/api/execute", {
  method: "POST",
  headers: {
    "Content-Type": "application/json",
    "X-API-Key": API_KEY,
  },
  body: JSON.stringify({
    capability: "web_search",
    input: {
      query: "transformer architecture explained",
      max_results: 5,
    },
    payment: {
      method: "stripe",
      max_cost_usd: 0.10,
    },
  }),
});

const data = await result.json();

// data.result     - the connector's response
// data.cost_usd   - actual cost charged
// data.latency_ms - execution time
// data.connector  - which connector handled the request
console.log("Results:", data.result);
console.log("Cost:", data.cost_usd);`}
                </CodeBlock>
              </div>

              {/* Example 3 */}
              <div className="space-y-3">
                <h3 className="text-lg font-semibold text-foreground">
                  3. Browse the Marketplace with Filters
                </h3>
                <p className="text-sm text-text-secondary">
                  Query the marketplace to discover connectors. Filter by
                  category, sort by rating or cost, and paginate through results.
                </p>
                <CodeBlock>
{`const API_KEY = "uap_sk_live_...";

// Search for search connectors, sorted by rating
const params = new URLSearchParams({
  category: "search",
  sort_by: "rating",
  page: "1",
  per_page: "10",
});

const response = await fetch(
  \`https://api.uap.dev/api/marketplace?\${params}\`,
  {
    headers: { "X-API-Key": API_KEY },
  }
);

const { connectors, pagination } = await response.json();

// Display connector details
connectors.forEach((c) => {
  console.log(\`\${c.provider} - \${c.capability}\`);
  console.log(\`  Cost: $\${c.cost_per_call} | Latency: \${c.avg_latency_ms}ms\`);
  console.log(\`  Rating: \${c.rating_avg}/5 (\${c.rating_count} reviews)\`);
  console.log(\`  SLA: \${c.sla_tier || "none"} | Health: \${c.health_status}\`);
});

console.log(
  \`Page \${pagination.page} of \${Math.ceil(pagination.total / pagination.per_page)}\`
);`}
                </CodeBlock>
              </div>

              {/* Authentication note */}
              <div className="rounded-lg border border-uap-border bg-surface p-6">
                <h3 className="mb-2 text-lg font-semibold text-foreground">
                  Authentication
                </h3>
                <p className="text-sm text-text-secondary leading-relaxed">
                  All authenticated endpoints require the{" "}
                  <code className="rounded bg-elevated px-1.5 py-0.5 font-mono text-xs text-cyan">
                    X-API-Key
                  </code>{" "}
                  header. You can create an API key by calling{" "}
                  <code className="rounded bg-elevated px-1.5 py-0.5 font-mono text-xs text-cyan">
                    POST /api/account
                  </code>{" "}
                  or through the login page. Keep your key secure and never
                  expose it in client-side code.
                </p>
              </div>

              {/* Error handling note */}
              <div className="rounded-lg border border-uap-border bg-surface p-6">
                <h3 className="mb-2 text-lg font-semibold text-foreground">
                  Error Handling
                </h3>
                <p className="mb-3 text-sm text-text-secondary leading-relaxed">
                  All error responses follow a consistent shape. Use the{" "}
                  <code className="rounded bg-elevated px-1.5 py-0.5 font-mono text-xs text-cyan">
                    detail
                  </code>{" "}
                  field for user-facing messages and{" "}
                  <code className="rounded bg-elevated px-1.5 py-0.5 font-mono text-xs text-cyan">
                    status_code
                  </code>{" "}
                  for programmatic handling.
                </p>
                <CodeBlock>
{`// Error response shape:
// {
//   "detail": "Insufficient funds for this request.",
//   "status_code": 402
// }

try {
  const res = await fetch("https://api.uap.dev/api/execute", { ... });
  if (!res.ok) {
    const error = await res.json();
    console.error(\`Error \${error.status_code}: \${error.detail}\`);
  }
} catch (err) {
  console.error("Network error:", err.message);
}`}
                </CodeBlock>
              </div>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </main>
  );
}
