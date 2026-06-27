import type {
  AnalyticsResponse, AssistantResponse, CommuteOut, ForecastResponse, HistoryResponse,
  Place, PredictResponse, RecommendationResponse, TransportMode, UserOut,
} from "./types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000/api/v1";

const TOKEN_KEY = "commuteai_token";

export function getToken(): string | null {
  if (typeof window === "undefined") return null;
  return window.localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string) {
  window.localStorage.setItem(TOKEN_KEY, token);
}

export function clearToken() {
  window.localStorage.removeItem(TOKEN_KEY);
}

class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, options: RequestInit = {}, auth = false): Promise<T> {
  const headers: Record<string, string> = { ...(options.headers as Record<string, string>) };
  if (options.body && !(options.body instanceof URLSearchParams)) {
    headers["Content-Type"] = "application/json";
  }
  if (auth) {
    const token = getToken();
    if (token) headers["Authorization"] = `Bearer ${token}`;
  }

  const res = await fetch(`${API_BASE_URL}${path}`, { ...options, headers });
  if (!res.ok) {
    const body = await res.json().catch(() => ({ detail: res.statusText }));
    throw new ApiError(res.status, body.detail || "Request failed");
  }
  return res.json() as Promise<T>;
}

// ---------------------------------------------------------------------------
// Auth
// ---------------------------------------------------------------------------
export async function register(payload: {
  full_name: string; email: string; password: string;
  home_address?: string; office_address?: string;
  preferred_mode?: TransportMode; default_arrival_time?: string;
}): Promise<UserOut> {
  return request<UserOut>("/auth/register", { method: "POST", body: JSON.stringify(payload) });
}

export async function login(email: string, password: string): Promise<{ access_token: string; user_id: string }> {
  const body = new URLSearchParams({ username: email, password });
  return request("/auth/login", { method: "POST", body });
}

export async function getMe(): Promise<UserOut> {
  return request<UserOut>("/users/me", {}, true);
}

export async function updateMe(payload: Partial<{
  full_name: string; home_address: string; home_lat: number; home_lng: number;
  office_address: string; office_lat: number; office_lng: number;
  preferred_mode: TransportMode; default_arrival_time: string; units: string;
  notif_departure: boolean; notif_surge: boolean; notif_weekly: boolean;
}>): Promise<UserOut> {
  return request<UserOut>("/users/me", { method: "PATCH", body: JSON.stringify(payload) }, true);
}

// ---------------------------------------------------------------------------
// Predict / Route / Forecast
// ---------------------------------------------------------------------------
export async function predict(
  origin: Place, destination: Place, transport_mode: TransportMode, departure_time?: string
): Promise<PredictResponse> {
  return request<PredictResponse>("/predict", {
    method: "POST",
    body: JSON.stringify({ origin, destination, transport_mode, departure_time }),
  }, true);
}

export async function forecast(
  origin: Place, destination: Place, transport_mode: TransportMode, horizons_minutes = [15, 30, 60, 120]
): Promise<ForecastResponse> {
  return request<ForecastResponse>("/forecast", {
    method: "POST",
    body: JSON.stringify({ origin, destination, transport_mode, horizons_minutes }),
  }, true);
}

// ---------------------------------------------------------------------------
// Recommendation
// ---------------------------------------------------------------------------
export async function getRecommendation(params: {
  desired_arrival_time: string;
  origin_lat: number; origin_lng: number;
  destination_lat: number; destination_lng: number;
  transport_mode: TransportMode;
  commute_id?: string;
}): Promise<RecommendationResponse> {
  const qs = new URLSearchParams();
  Object.entries(params).forEach(([k, v]) => { if (v !== undefined) qs.set(k, String(v)); });
  return request<RecommendationResponse>(`/recommendation?${qs.toString()}`, {}, true);
}

// ---------------------------------------------------------------------------
// Commutes
// ---------------------------------------------------------------------------
export async function saveCommute(payload: {
  label?: string; origin_address: string; origin_lat: number; origin_lng: number;
  destination_address: string; destination_lat: number; destination_lng: number;
  transport_mode: TransportMode; desired_arrival_time: string; is_default?: boolean;
}): Promise<CommuteOut> {
  return request<CommuteOut>("/save-commute", { method: "POST", body: JSON.stringify(payload) }, true);
}

// ---------------------------------------------------------------------------
// Assistant
// ---------------------------------------------------------------------------
export async function queryAssistant(question: string, topK = 5): Promise<AssistantResponse> {
  return request<AssistantResponse>(
    "/assistant/query",
    { method: "POST", body: JSON.stringify({ question, top_k: topK, include_sources: true }) },
    true,
  );
}

// ---------------------------------------------------------------------------
// Analytics / History
// ---------------------------------------------------------------------------
export async function getAnalytics(days = 30): Promise<AnalyticsResponse> {
  return request<AnalyticsResponse>(`/analytics?days=${days}`, {}, true);
}

export async function getHistory(limit = 20, offset = 0): Promise<HistoryResponse> {
  return request<HistoryResponse>(`/history?limit=${limit}&offset=${offset}`, {}, true);
}

export { ApiError };
