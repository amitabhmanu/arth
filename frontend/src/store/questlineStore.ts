import { create } from 'zustand';
import * as questlineApi from '@/services/api/questlines';
import type { Questline, QuestlineBeat } from '@/services/api/questlines';

interface QuestlineState {
  questlines: Questline[];
  currentBeat: QuestlineBeat | null;
  isLoading: boolean;
  error: string | null;
  
  // Actions
  loadQuestlines: (sessionId: string, filters?: { mentorId?: string; regionId?: string }) => Promise<void>;
  loadMentorQuestlines: (sessionId: string, mentorId: string) => Promise<void>;
  loadRegionalQuestlines: (sessionId: string, regionId: string) => Promise<void>;
  loadMultiMentorQuestlines: (sessionId: string) => Promise<void>;
  loadQuestlineBeat: (sessionId: string, questlineId: string, beatId?: string, questlineType?: string, mentorId?: string, regionId?: string) => Promise<void>;
  reset: () => void;
}

export const useQuestlineStore = create<QuestlineState>((set, get) => ({
  questlines: [],
  currentBeat: null,
  isLoading: false,
  error: null,

  loadQuestlines: async (sessionId: string, filters?: { mentorId?: string; regionId?: string }) => {
    set({ isLoading: true, error: null });
    try {
      const response = await questlineApi.getAvailableQuestlines(sessionId, filters);
      set({ questlines: response.questlines, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load questlines', isLoading: false });
    }
  },

  loadMentorQuestlines: async (sessionId: string, mentorId: string) => {
    set({ isLoading: true, error: null });
    try {
      const response = await questlineApi.getMentorQuestlines(sessionId, mentorId);
      set({ questlines: response.questlines, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load mentor questlines', isLoading: false });
    }
  },

  loadRegionalQuestlines: async (sessionId: string, regionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const response = await questlineApi.getRegionalQuestlines(sessionId, regionId);
      set({ questlines: response.questlines, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load regional questlines', isLoading: false });
    }
  },

  loadMultiMentorQuestlines: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const response = await questlineApi.getMultiMentorQuestlines(sessionId);
      set({ questlines: response.questlines, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load multi-mentor questlines', isLoading: false });
    }
  },

  loadQuestlineBeat: async (sessionId: string, questlineId: string, beatId?: string, questlineType?: string, mentorId?: string, regionId?: string) => {
    set({ isLoading: true, error: null });
    try {
      const beat = await questlineApi.getQuestlineBeat(sessionId, questlineId, beatId, questlineType as any, mentorId, regionId);
      set({ currentBeat: beat, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load questline beat', isLoading: false });
    }
  },

  reset: () => {
    set({
      questlines: [],
      currentBeat: null,
      isLoading: false,
      error: null,
    });
  },
}));


