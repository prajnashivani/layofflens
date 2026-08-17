"""HTTP client for LayoffLens API — types mirror shared/contracts/openapi.yaml."""

export interface Filing {
  id: string;
  employer_name: string;
  state: string;
  employee_count: number;
  confidence_score: number;
  effective_date: string;
  sources: string[];
}

export interface FilingListResponse {
  items: Filing[];
  total: number;
}

export interface SearchResult {
  employer_name: string;
  confidence_score: number;
  latest_filing_id?: string;
}

export interface SearchResponse {
  results: SearchResult[];
}

export interface AlertRule {
  id: string;
  name: string;
  employer_pattern?: string;
  state?: string;
  min_confidence: number;
  channels: string[];
}

const BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8000";

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json", ...init?.headers },
    ...init,
  });
  if (!response.ok) {
    throw new Error(`API error ${response.status}: ${path}`);
  }
  return response.json() as Promise<T>;
}

export const api = {
  listFilings: (params?: Record<string, string | number>) => {
    const qs = params ? `?${new URLSearchParams(params as Record<string, string>)}` : "";
    return request<FilingListResponse>(`/v1/filings${qs}`);
  },
  getFiling: (id: string) => request<Filing>(`/v1/filings/${id}`),
  search: (q: string) =>
    request<SearchResponse>(`/v1/search?${new URLSearchParams({ q })}`),
  listAlertRules: () =>
    request<{ items: AlertRule[] }>("/v1/alerts/rules"),
};
