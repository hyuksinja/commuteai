export type TransportMode = "car" | "bike" | "metro" | "bus" | "walk" | "mixed";

export interface Place {
  address?: string;
  lat?: number;
  lng?: number;
}

export interface PredictResponse {
  departure_time: string;
  predicted_duration_min: number;
  predicted_distance_km: number;
  confidence_score: number;
  model_version: string;
}

export interface ForecastItem {
  horizon_minutes: number;
  target_time: string;
  predicted_duration_min: number;
}

export interface ForecastResponse {
  reference_time: string;
  model_version: string;
  items: ForecastItem[];
}

export interface AlternativeWindow {
  departure_time: string;
  arrival_time: string;
  predicted_duration_min: number;
}

export interface RecommendationResponse {
  desired_arrival_time: string;
  recommended_departure: string;
  expected_arrival: string;
  expected_duration_min: number;
  naive_duration_min: number;
  time_saved_min: number;
  confidence_score: number;
  model_version: string;
  alternatives: AlternativeWindow[];
}

export interface CommuteOut {
  id: string;
  user_id: string;
  label: string | null;
  origin_address: string;
  origin_lat: number;
  origin_lng: number;
  destination_address: string;
  destination_lat: number;
  destination_lng: number;
  transport_mode: TransportMode;
  desired_arrival_time: string;
  distance_km: number | null;
  is_default: boolean;
  created_at: string;
}

export interface DailyPoint {
  period_date: string;
  trips_count: number;
  avg_duration_min: number | null;
  avg_optimized_duration_min: number | null;
  minutes_saved: number;
  on_time_rate: number | null;
  dominant_mode: TransportMode | null;
}

export interface ModeShare {
  transport_mode: TransportMode;
  trip_count: number;
  share_pct: number;
}

export interface AnalyticsResponse {
  range_start: string;
  range_end: string;
  total_trips: number;
  total_minutes_saved: number;
  avg_daily_commute_min: number | null;
  on_time_rate: number | null;
  daily: DailyPoint[];
  mode_breakdown: ModeShare[];
  note?: string | null;
}

export interface HistoryItem {
  id: string;
  commute_id: string | null;
  requested_departure: string;
  predicted_duration_min: number;
  actual_duration_min: number | null;
  model_version: string;
  confidence_score: number | null;
  created_at: string;
}

export interface HistoryResponse {
  total: number;
  limit: number;
  offset: number;
  items: HistoryItem[];
}

export interface AssistantSource {
  source: string;
  text: string;
  similarity: number | null;
}

export interface AssistantResponse {
  answer: string;
  sources: AssistantSource[];
}

export interface UserOut {
  id: string;
  full_name: string;
  email: string;
  home_address: string | null;
  home_lat: number | null;
  home_lng: number | null;
  office_address: string | null;
  office_lat: number | null;
  office_lng: number | null;
  preferred_mode: TransportMode;
  default_arrival_time: string;
  units: string;
  notif_departure: boolean;
  notif_surge: boolean;
  notif_weekly: boolean;
  created_at: string;
}
