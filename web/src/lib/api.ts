import { ApiError } from "./types";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL || "";

function getApiKey(): string | null {
  if (typeof window === "undefined") return null;
  return localStorage.getItem("uap_api_key");
}

class ApiClientError extends Error {
  status: number;
  detail: string;

  constructor(status: number, detail: string) {
    super(detail);
    this.name = "ApiClientError";
    this.status = status;
    this.detail = detail;
  }
}

async function request<T>(
  method: string,
  path: string,
  options?: {
    body?: unknown;
    params?: Record<string, string>;
    auth?: boolean;
  }
): Promise<T> {
  const url = new URL(`${BASE_URL}${path}`, window.location.origin);

  if (options?.params) {
    Object.entries(options.params).forEach(([key, value]) => {
      if (value !== undefined && value !== "") {
        url.searchParams.set(key, value);
      }
    });
  }

  const headers: Record<string, string> = {
    "Content-Type": "application/json",
  };

  const apiKey = getApiKey();
  if (apiKey && options?.auth !== false) {
    headers["X-API-Key"] = apiKey;
  }

  const response = await fetch(url.toString(), {
    method,
    headers,
    body: options?.body ? JSON.stringify(options.body) : undefined,
  });

  if (!response.ok) {
    let detail = "An unexpected error occurred";
    try {
      const err: ApiError = await response.json();
      detail = err.detail || detail;
    } catch {
      detail = response.statusText;
    }
    throw new ApiClientError(response.status, detail);
  }

  return response.json();
}

export const apiClient = {
  get<T>(path: string, params?: Record<string, string>): Promise<T> {
    return request<T>("GET", path, { params });
  },

  post<T>(path: string, body?: unknown): Promise<T> {
    return request<T>("POST", path, { body });
  },

  put<T>(path: string, body?: unknown): Promise<T> {
    return request<T>("PUT", path, { body });
  },

  delete<T>(path: string): Promise<T> {
    return request<T>("DELETE", path);
  },
};

export { ApiClientError };
