import { apiClient } from './client';
import type { Achievement } from '@/types/achievements';

export type AchievementResponse = {
  id: string;
  session_id: string;
  achievement_type: string;
  unlocked_at: string;
  metadata: Record<string, any>;
};

export type UnlockAchievementRequest = {
  achievement_type: string;
  metadata?: Record<string, any>;
};

export const achievementsApi = {
  async getAchievements(sessionId: string): Promise<Achievement[]> {
    const response = await apiClient.instance.get<AchievementResponse[]>(
      `/achievements/${sessionId}`
    );
    return response.data.map(ach => ({
      id: ach.id,
      sessionId: ach.session_id,
      achievementType: ach.achievement_type,
      unlockedAt: ach.unlocked_at,
      metadata: ach.metadata || {}
    }));
  },

  async unlockAchievement(
    sessionId: string,
    request: UnlockAchievementRequest
  ): Promise<Achievement> {
    const response = await apiClient.instance.post<AchievementResponse>(
      `/achievements/${sessionId}/unlock`,
      request
    );
    return {
      id: response.data.id,
      sessionId: response.data.session_id,
      achievementType: response.data.achievement_type,
      unlockedAt: response.data.unlocked_at,
      metadata: response.data.metadata || {}
    };
  },

  async checkAchievements(sessionId: string): Promise<Achievement[]> {
    const response = await apiClient.instance.post<AchievementResponse[]>(
      `/achievements/${sessionId}/check`
    );
    return response.data.map(ach => ({
      id: ach.id,
      sessionId: ach.session_id,
      achievementType: ach.achievement_type,
      unlockedAt: ach.unlocked_at,
      metadata: ach.metadata || {}
    }));
  },
};

