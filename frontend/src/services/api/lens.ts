import { apiClient } from './client';

export interface Lens {
  lens: string;
  name: string;
  description: string;
  focus: string[];
  color: string;
}

export interface ActiveLens {
  active_lens: string;
  lens_info: Lens;
}

export interface LensHistory {
  history: Array<{
    lens: string;
    switched_at: string;
    from_lens: string;
  }>;
  total_switches: number;
}

export interface SetLensRequest {
  lens: string;
}

export async function getAvailableLenses(): Promise<{ available_lenses: Lens[] }> {
  const response = await apiClient.instance.get<{ available_lenses: Lens[] }>('/lens/available');
  return response.data;
}

export async function getActiveLens(sessionId: string): Promise<ActiveLens> {
  const response = await apiClient.instance.get<ActiveLens>(`/lens/${sessionId}/active`);
  return response.data;
}

export async function setActiveLens(sessionId: string, lens: string): Promise<ActiveLens> {
  const response = await apiClient.instance.post<ActiveLens>(`/lens/${sessionId}/set`, { lens });
  return response.data;
}

export async function getLensHistory(sessionId: string): Promise<LensHistory> {
  const response = await apiClient.instance.get<LensHistory>(`/lens/${sessionId}/history`);
  return response.data;
}

