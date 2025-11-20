import { create } from 'zustand';
import { WorldStateManager } from '@/core/worldState/WorldStateManager';
import type { WorldStateData, Consequence } from '@/types/worldState';
import { worldStateApi } from '@/services/api/worldState';

interface WorldStateStore {
  manager: WorldStateManager | null;
  isLoading: boolean;
  error: string | null;

  loadWorldState: (sessionId: string) => Promise<void>;
  updateWorldState: (sessionId: string, consequences: Consequence[]) => Promise<void>;
  processConsequenceQueue: (sessionId: string) => Promise<void>;
  setManager: (manager: WorldStateManager) => void;
  clearWorldState: () => void;
}

export const useWorldStateStore = create<WorldStateStore>((set, get) => ({
  manager: null,
  isLoading: false,
  error: null,

  setManager: (manager) => {
    set({ manager, error: null });
  },

  loadWorldState: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const worldStateData = await worldStateApi.getWorldState(sessionId);
      const manager = new WorldStateManager(worldStateData);
      set({ manager, isLoading: false, error: null });
    } catch (error: any) {
      set({
        isLoading: false,
        error: error.message || 'Failed to load world state'
      });
    }
  },

  updateWorldState: async (sessionId: string, consequences: Consequence[]) => {
    set({ isLoading: true, error: null });
    try {
      const worldStateData = await worldStateApi.updateWorldState(sessionId, {
        trigger: 'player_choice',
        consequences
      });
      const manager = new WorldStateManager(worldStateData);
      set({ manager, isLoading: false, error: null });
    } catch (error: any) {
      set({
        isLoading: false,
        error: error.message || 'Failed to update world state'
      });
    }
  },

  processConsequenceQueue: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const worldStateData = await worldStateApi.processConsequenceQueue(sessionId);
      const manager = new WorldStateManager(worldStateData);
      set({ manager, isLoading: false, error: null });
    } catch (error: any) {
      set({
        isLoading: false,
        error: error.message || 'Failed to process consequence queue'
      });
    }
  },

  clearWorldState: () => {
    set({ manager: null, error: null });
  },
}));

