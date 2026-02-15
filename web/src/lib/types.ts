export interface Pagination {
  page: number;
  per_page: number;
  total: number;
}

export interface PriceRange {
  min: number;
  max: number;
}

export interface LatencyRange {
  min_ms: number;
  max_ms: number;
}

export interface Capability {
  id: string;
  name: string;
  category: string;
  description: string;
  connector_count: number;
  price_range: PriceRange;
  latency_range: LatencyRange;
  min_trust_tier: number;
}

export interface CapabilityListResponse {
  capabilities: Capability[];
  pagination: Pagination;
}

export interface Connector {
  id: string;
  provider: string;
  version: string;
  latency_class: string;
  avg_latency_ms: number | null;
  p95_latency_ms: number | null;
  uptime_30d: number | null;
  error_rate_7d: number | null;
  reliability_score: number | null;
  cost_per_call: number;
  data_source: string | null;
  freshness: string | null;
  input_schema: Record<string, unknown>;
  extra_output_fields: string[];
  routing_share: number | null;
}

export interface CapabilityConnectorsResponse {
  capability: string;
  connectors: Connector[];
  meta: { cost_usd: number };
}

export interface PaymentMethod {
  type: "usdc" | "stripe";
  wallet?: string;
  last4?: string;
}

export interface AccountCreateRequest {
  wallet_address?: string;
  email?: string;
  display_name?: string;
}

export interface AccountCreateResponse {
  account_id: string;
  api_key: string;
  trust_tier: number;
  created_at: string;
}

export interface AccountDetail {
  account_id: string;
  trust_tier: number;
  routing_strategy: "auto" | "cheapest" | "fastest";
  preferred_connectors: Record<string, string>;
  daily_spend_limit: number | null;
  daily_spend_used: number;
  daily_spend_resets_at: string | null;
  total_transactions: number;
  total_spend_usd: number;
  payment_methods: PaymentMethod[];
}

export interface PreferencesUpdate {
  routing_strategy?: "auto" | "cheapest" | "fastest";
  daily_spend_limit?: number | null;
  preferred_connectors?: Record<string, string>;
}

export interface Transaction {
  id: string;
  connector_id: string;
  capability_id: string;
  status: string;
  latency_ms: number;
  cost_usd: number;
  payment_method: string;
  payment_status: string;
  cache_hit: boolean;
  created_at: string;
}

export interface TransactionListResponse {
  transactions: Transaction[];
  pagination: Pagination;
}

export interface MarketplaceConnector {
  id: string;
  provider: string;
  capability: string;
  category: string;
  version: string;
  cost_per_call: number;
  avg_latency_ms: number | null;
  p95_latency_ms: number | null;
  uptime_30d: number | null;
  error_rate_7d: number | null;
  reliability_score: number | null;
  latency_class: string;
  health_status: "healthy" | "degraded" | "unhealthy";
  sla_tier: "bronze" | "silver" | "gold" | null;
  rating_avg: number | null;
  rating_count: number;
}

export interface MarketplaceListResponse {
  connectors: MarketplaceConnector[];
  pagination: Pagination;
}

export interface ConnectorBenchmarks {
  connector_id: string;
  provider: string;
  capability: string;
  avg_latency_ms: number;
  p95_latency_ms: number;
  p99_latency_ms: number;
  uptime_30d: number;
  error_rate_7d: number;
  total_requests_30d: number;
}

export interface ConnectorSLA {
  connector_id: string;
  tier: "bronze" | "silver" | "gold";
  uptime_guarantee: number;
  max_latency_ms: number;
  error_rate_cap: number;
  penalty_credits: number;
}

export interface RatingSubmit {
  score: number;
  comment?: string;
}

export interface PartnerRegisterRequest {
  company_name: string;
  domain: string;
  contact_email: string;
  description: string;
}

export interface PartnerRegisterResponse {
  partner_id: string;
  api_key: string;
  status: string;
}

export interface PartnerDashboard {
  partner_id: string;
  company_name: string;
  total_connectors: number;
  active_connectors: number;
  total_revenue_usd: number;
  total_payouts_usd: number;
  connectors: PartnerConnector[];
}

export interface PartnerConnector {
  id: string;
  capability: string;
  version: string;
  status: string;
  review_status: string;
  total_calls: number;
  revenue_usd: number;
}

export interface Settlement {
  id: string;
  partner_id: string;
  amount_usd: number;
  period_start: string;
  period_end: string;
  status: string;
  paid_at: string | null;
}

export interface SettlementListResponse {
  settlements: Settlement[];
  pagination: Pagination;
}

export interface Composition {
  id: string;
  account_id: string;
  name: string;
  parent_connector_id: string;
  child_connector_id: string;
  created_at: string;
}

export interface CompositionCreateRequest {
  name: string;
  parent_connector_id: string;
  child_connector_id: string;
}

export interface ApiError {
  detail: string;
  status_code: number;
}
