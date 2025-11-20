import { create } from 'zustand';
import { timeOfDayApi } from '@/services/api/timeOfDay';
import type { TimeOfDayState } from '@/types/timeOfDay';

interface TimeOfDayStore {
  currentTime: TimeOfDayState | null;
  isLoading: boolean;
  error: string | null;
  loadCurrentTime: (sessionId: string) => Promise<void>;
  advancePhase: (sessionId: string) => Promise<void>;
  recordActivity: (sessionId: string, activityType: string, activityData?: Record<string, any>) => Promise<void>;
  clearTime: () => void;
}

export const useTimeOfDayStore = create<TimeOfDayStore>((set, get) => ({
  currentTime: null,
  isLoading: false,
  error: null,

  loadCurrentTime: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const time = await timeOfDayApi.getCurrentTime(sessionId);
      console.log('Time of day loaded:', JSON.stringify(time, null, 2));
      set({ currentTime: time, isLoading: false });
    } catch (error: any) {
      console.error('Failed to load time of day:', error);
      set({ error: error.message || 'Failed to load time of day', isLoading: false, currentTime: null });
    }
  },

  advancePhase: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const result = await timeOfDayApi.advancePhase(sessionId);
      // Update current time with the new phase
      const currentTime = get().currentTime;
      if (currentTime) {
        set({
          currentTime: {
            ...currentTime,
            current_phase: result.current_phase,
            day_number: result.day_number,
            phase_number: result.phase_number,
            phase_started_at: result.phase_started_at,
            available_activities: result.available_activities,
            phase_description: result.phase_description,
            is_last_phase: result.phase_number >= 3,
            next_phase: result.phase_number >= 3 ? 'morning' : result.available_activities.length > 0 ? result.current_phase : 'morning',
          },
          isLoading: false,
        });
      } else {
        // If no current time, reload it
        await get().loadCurrentTime(sessionId);
      }
    } catch (error: any) {
      set({ error: error.message || 'Failed to advance phase', isLoading: false });
    }
  },

  recordActivity: async (sessionId: string, activityType: string, activityData?: Record<string, any>) => {
    try {
      await timeOfDayApi.recordActivity(sessionId, activityType, activityData);
      // Reload current time to get updated activities
      await get().loadCurrentTime(sessionId);
    } catch (error: any) {
      set({ error: error.message || 'Failed to record activity' });
    }
  },

  clearTime: () => {
    set({ currentTime: null, error: null });
  },
}));

