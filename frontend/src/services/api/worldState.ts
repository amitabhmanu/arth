import { apiClient } from './client';
import type { WorldStateData, Consequence } from '@/types/worldState';

export type WorldStateResponse = {
  id: string;
  session_id: string;
  global_state: Record<string, any>;
  consequence_queue: Consequence[];
  created_at: string;
  updated_at: string | null;
};

export type UpdateWorldStateRequest = {
  trigger: string;
  choice_id?: string;
  consequences: Consequence[];
};

export const worldStateApi = {
  async getWorldState(sessionId: string): Promise<WorldStateData> {
    const response = await apiClient.instance.get<WorldStateResponse>(
      `/world-state/${sessionId}`
    );
    return {
      globalState: response.data.global_state || {},
      consequenceQueue: response.data.consequence_queue || [],
      lastUpdated: response.data.updated_at || response.data.created_at
    };
  },

  async updateWorldState(
    sessionId: string,
    request: UpdateWorldStateRequest
  ): Promise<WorldStateData> {
    const response = await apiClient.instance.post<WorldStateResponse>(
      `/world-state/${sessionId}/update`,
      request
    );
    return {
      globalState: response.data.global_state || {},
      consequenceQueue: response.data.consequence_queue || [],
      lastUpdated: response.data.updated_at || response.data.created_at
    };
  },

  async processConsequenceQueue(sessionId: string): Promise<WorldStateData> {
    const response = await apiClient.instance.post<WorldStateResponse>(
      `/world-state/${sessionId}/process-queue`
    );
    return {
      globalState: response.data.global_state || {},
      consequenceQueue: response.data.consequence_queue || [],
      lastUpdated: response.data.updated_at || response.data.created_at
    };
  },
};

