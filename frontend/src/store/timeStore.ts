import { create } from 'zustand';
import { TimeManager } from '@/core/time/TimeManager';
import type { TimeAllocationData, Activity } from '@/types/time';
import { timeApi } from '@/services/api/time';

interface TimeStore {
  manager: TimeManager | null;
  isLoading: boolean;
  error: string | null;

  loadTimeAllocation: (sessionId: string) => Promise<void>;
  allocateActivity: (sessionId: string, activity: Omit<Activity, 'id' | 'timestamp'>) => Promise<void>;
  resetDay: (sessionId: string) => Promise<void>;
  setManager: (manager: TimeManager) => void;
  clearTimeAllocation: () => void;
}

export const useTimeStore = create<TimeStore>((set, get) => ({
  manager: null,
  isLoading: false,
  error: null,

  setManager: (manager) => {
    set({ manager, error: null });
  },

  loadTimeAllocation: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const allocationData = await timeApi.getTimeStatus(sessionId);
      const manager = new TimeManager(allocationData);
      set({ manager, isLoading: false, error: null });
    } catch (error: any) {
      set({
        isLoading: false,
        error: error.message || 'Failed to load time allocation'
      });
    }
  },

  allocateActivity: async (sessionId: string, activity: Omit<Activity, 'id' | 'timestamp'>) => {
    set({ isLoading: true, error: null });
    try {
      const allocationData = await timeApi.allocateActivity(sessionId, {
        activity_type: activity.type,
        cost: activity.cost,
        region_id: activity.regionId,
        mentor_id: activity.mentorId
      });
      const manager = new TimeManager(allocationData);
      set({ manager, isLoading: false, error: null });
    } catch (error: any) {
      set({
        isLoading: false,
        error: error.message || 'Failed to allocate activity'
      });
      throw error;
    }
  },

  resetDay: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const allocationData = await timeApi.resetDay(sessionId);
      const manager = new TimeManager(allocationData);
      set({ manager, isLoading: false, error: null });
    } catch (error: any) {
      set({
        isLoading: false,
        error: error.message || 'Failed to reset day'
      });
    }
  },

  clearTimeAllocation: () => {
    set({ manager: null, error: null });
  },
}));

