import { apiClient } from './client';
import type { TimeAllocationData, Activity, AttentionProgressionData } from '@/types/time';

export type TimeAllocationResponse = {
  id: string;
  session_id: string;
  allocation_date: string;
  total_attention_points: number;
  used_attention_points: number;
  remaining_points: number;
  activities: Activity[];
  created_at: string;
  updated_at: string | null;
};

export type AllocateActivityRequest = {
  activity_type: string;
  cost: number;
  region_id?: string;
  mentor_id?: string;
  location_id?: string;
};

export const timeApi = {
  async getTimeStatus(sessionId: string): Promise<TimeAllocationData> {
    const response = await apiClient.instance.get<TimeAllocationResponse>(
      `/time/${sessionId}/status`
    );
    return {
      currentDate: response.data.allocation_date,
      totalAttentionPoints: response.data.total_attention_points,
      usedAttentionPoints: response.data.used_attention_points,
      activities: response.data.activities || [],
      lastReset: response.data.created_at
    };
  },

  async allocateActivity(
    sessionId: string,
    request: AllocateActivityRequest
  ): Promise<TimeAllocationData> {
    const response = await apiClient.instance.post<TimeAllocationResponse>(
      `/time/${sessionId}/allocate`,
      request
    );
    return {
      currentDate: response.data.allocation_date,
      totalAttentionPoints: response.data.total_attention_points,
      usedAttentionPoints: response.data.used_attention_points,
      activities: response.data.activities || [],
      lastReset: response.data.created_at
    };
  },

  async resetDay(sessionId: string): Promise<TimeAllocationData> {
    const response = await apiClient.instance.post<TimeAllocationResponse>(
      `/time/${sessionId}/reset`
    );
    return {
      currentDate: response.data.allocation_date,
      totalAttentionPoints: response.data.total_attention_points,
      usedAttentionPoints: response.data.used_attention_points,
      activities: response.data.activities || [],
      lastReset: response.data.created_at
    };
  },

  async getProgression(sessionId: string): Promise<AttentionProgressionData> {
    const response = await apiClient.instance.get<{
      base_points: number;
      bonus_points: number;
      total_points: number;
      progression_level: number;
      unlocked_achievements: string[];
    }>(`/time/${sessionId}/progression`);
    return {
      basePoints: response.data.base_points,
      bonusPoints: response.data.bonus_points,
      totalPoints: response.data.total_points,
      progressionLevel: response.data.progression_level,
      unlockedAchievements: response.data.unlocked_achievements || []
    };
  },
};

