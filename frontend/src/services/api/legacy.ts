import { apiClient } from './client';

export interface LegacyItem {
  id: string;
  legacy_type: string;
  title: string;
  description: string;
  source_id?: string;
  source_type?: string;
  persistence_score: number;
  mutation_history: Array<{
    timestamp: string;
    mutation: Record<string, any>;
  }>;
  impact_data: Record<string, any>;
  metadata: Record<string, any>;
  created_at: string;
  last_updated?: string;
}

export interface TrackLegacyRequest {
  legacy_type: string;
  title: string;
  description: string;
  source_id?: string;
  source_type?: string;
  impact_data?: Record<string, any>;
}

export interface LegacyImpact {
  legacy_id: string;
  impact_data: Record<string, any>;
  persistence_score: number;
  mutations_count: number;
}

export interface LegacyNetwork {
  legacy_items: LegacyItem[];
  total: number;
}

export interface LegacyImpactSummary {
  total_legacy_items: number;
  average_persistence: number;
  legacy_by_type: Record<string, Array<{
    id: string;
    title: string;
    persistence_score: number;
  }>>;
  high_persistence_items: Array<{
    id: string;
    title: string;
    persistence_score: number;
  }>;
}

export async function getLegacy(
  sessionId: string,
  legacy_type?: string,
  min_persistence?: number,
  limit?: number,
  offset?: number
): Promise<LegacyNetwork> {
  const params = new URLSearchParams();
  if (legacy_type) params.append('legacy_type', legacy_type);
  if (min_persistence !== undefined) params.append('min_persistence', min_persistence.toString());
  if (limit) params.append('limit', limit.toString());
  if (offset) params.append('offset', offset.toString());
  
  const response = await apiClient.instance.get<LegacyNetwork>(`/legacy/${sessionId}?${params.toString()}`);
  return response.data;
}

export async function getLegacyItem(sessionId: string, legacyId: string): Promise<LegacyItem> {
  const response = await apiClient.instance.get<LegacyItem>(`/legacy/${sessionId}/${legacyId}`);
  return response.data;
}

export async function trackLegacy(
  sessionId: string,
  request: TrackLegacyRequest
): Promise<{ id: string; legacy_type: string; title: string; description: string; persistence_score: number; created_at: string }> {
  const response = await apiClient.instance.post<{ id: string; legacy_type: string; title: string; description: string; persistence_score: number; created_at: string }>(
    `/legacy/${sessionId}`,
    request
  );
  return response.data;
}

export async function getLegacyImpact(sessionId: string): Promise<LegacyImpactSummary> {
  const response = await apiClient.instance.get<LegacyImpactSummary>(`/legacy/${sessionId}/impact`);
  return response.data;
}

export async function recalculatePersistence(sessionId: string): Promise<{ updated_count: number; message: string }> {
  const response = await apiClient.instance.post<{ updated_count: number; message: string }>(
    `/legacy/${sessionId}/calculate`
  );
  return response.data;
}

export async function calculateMutation(
  sessionId: string,
  legacyId: string,
  timePassedDays: number = 30
): Promise<{ mutation: Record<string, any>; new_persistence_score: number }> {
  const response = await apiClient.instance.post<{ mutation: Record<string, any>; new_persistence_score: number }>(
    `/legacy/${sessionId}/${legacyId}/mutation`,
    { time_passed_days: timePassedDays }
  );
  return response.data;
}

export async function measureLegacyImpact(
  sessionId: string,
  legacyId: string
): Promise<LegacyImpact> {
  const response = await apiClient.instance.get<LegacyImpact>(`/legacy/${sessionId}/${legacyId}/impact`);
  return response.data;
}

