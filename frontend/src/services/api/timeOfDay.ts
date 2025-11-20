import { apiClient } from './client';
import type { TimeOfDayState, AdvancePhaseResponse } from '@/types/timeOfDay';

export const timeOfDayApi = {
  /**
   * Get current time of day state
   */
  async getCurrentTime(sessionId: string): Promise<TimeOfDayState> {
    const response = await apiClient.instance.get<TimeOfDayState>(
      `/time-of-day/${sessionId}`
    );
    return response.data;
  },

  /**
   * Advance to the next phase of the day
   */
  async advancePhase(sessionId: string): Promise<AdvancePhaseResponse> {
    const response = await apiClient.instance.post<AdvancePhaseResponse>(
      `/time-of-day/${sessionId}/advance`
    );
    return response.data;
  },

  /**
   * Record an activity in the current phase
   */
  async recordActivity(
    sessionId: string,
    activityType: string,
    activityData?: Record<string, any>
  ): Promise<TimeOfDayState> {
    const response = await apiClient.instance.post<TimeOfDayState>(
      `/time-of-day/${sessionId}/activity`,
      activityData,
      {
        params: {
          activity_type: activityType,
        },
      }
    );
    return response.data;
  },
};

