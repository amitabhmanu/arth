import { apiClient } from './client';
import type { NPCLocationsResponse, NPCLocation, InitializeScheduleResponse, NPCRoutine } from '@/types/npcSchedules';

export const npcSchedulesApi = {
  /**
   * Get locations of all NPCs for current time phase
   */
  async getNPCLocations(sessionId: string, regionId?: string): Promise<NPCLocationsResponse> {
    const params = regionId ? { region_id: regionId } : {};
    const response = await apiClient.get<NPCLocationsResponse>(
      `/api/v1/npc-schedules/${sessionId}/locations`,
      { params }
    );
    return response.data;
  },

  /**
   * Get current location of a specific NPC
   */
  async getNPCLocation(sessionId: string, npcId: string): Promise<NPCLocation> {
    const response = await apiClient.get<NPCLocation>(
      `/api/v1/npc-schedules/${sessionId}/npc/${npcId}/location`
    );
    return response.data;
  },

  /**
   * Initialize schedule for an NPC
   */
  async initializeNPCSchedule(sessionId: string, npcId: string): Promise<InitializeScheduleResponse> {
    const response = await apiClient.post<InitializeScheduleResponse>(
      `/api/v1/npc-schedules/${sessionId}/npc/${npcId}/initialize`
    );
    return response.data;
  },

  /**
   * Update an NPC's routine
   */
  async updateNPCRoutine(sessionId: string, npcId: string, routine: NPCRoutine): Promise<{ npc_id: string; routine: NPCRoutine; message: string }> {
    const response = await apiClient.put<{ npc_id: string; routine: NPCRoutine; message: string }>(
      `/api/v1/npc-schedules/${sessionId}/npc/${npcId}/routine`,
      { routine }
    );
    return response.data;
  },
};

