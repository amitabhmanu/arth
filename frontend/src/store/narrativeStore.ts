import { create } from 'zustand';
import * as narrativeApi from '@/services/api/narrative';
import type { Act1Status, DisruptionTrigger } from '@/services/api/narrative';

interface NarrativeState {
  act1Status: Act1Status | null;
  disruptionTriggers: DisruptionTrigger[];
  currentTransition: any | null;
  isLoading: boolean;
  error: string | null;
  
  // Actions
  loadAct1Status: (sessionId: string) => Promise<void>;
  loadDisruptionTriggers: () => Promise<void>;
  triggerDisruption: (sessionId: string, triggerId?: string, playerResponse?: string) => Promise<void>;
  completeAct1: (sessionId: string, confirm?: boolean) => Promise<void>;
  reset: () => void;
}

export const useNarrativeStore = create<NarrativeState>((set, get) => ({
  act1Status: null,
  disruptionTriggers: [],
  currentTransition: null,
  isLoading: false,
  error: null,

  loadAct1Status: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const status = await narrativeApi.getAct1Status(sessionId);
      set({ act1Status: status, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load Act I status', isLoading: false });
    }
  },

  loadDisruptionTriggers: async () => {
    set({ isLoading: true, error: null });
    try {
      const triggers = await narrativeApi.getDisruptionTriggers();
      set({ disruptionTriggers: triggers, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load disruption triggers', isLoading: false });
    }
  },

  triggerDisruption: async (sessionId: string, triggerId?: string, playerResponse?: string) => {
    set({ isLoading: true, error: null });
    try {
      await narrativeApi.triggerDisruption(sessionId, { trigger_id: triggerId, player_response: playerResponse });
      // Reload status after triggering
      await get().loadAct1Status(sessionId);
      set({ isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to trigger disruption', isLoading: false });
      throw error;
    }
  },

  completeAct1: async (sessionId: string, confirm: boolean = true) => {
    set({ isLoading: true, error: null });
    try {
      const result = await narrativeApi.completeAct1(sessionId, { confirm });
      // Store transition data
      set({ currentTransition: result.transition });
      // Reload status after completion
      await get().loadAct1Status(sessionId);
      set({ isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to complete Act I', isLoading: false });
      throw error;
    }
  },

  reset: () => {
    set({
      act1Status: null,
      disruptionTriggers: [],
      currentTransition: null,
      isLoading: false,
      error: null,
    });
  },
}));
