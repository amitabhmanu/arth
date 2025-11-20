import { create } from 'zustand';
import * as creationApi from '@/services/api/creations';
import type { Creation, CreationImpact } from '@/services/api/creations';

interface CreationState {
  creations: Creation[];
  currentCreation: Creation | null;
  impact: CreationImpact | null;
  isLoading: boolean;
  error: string | null;
  
  // Actions
  loadCreations: (sessionId: string, filters?: { type?: string; released?: string }) => Promise<void>;
  loadCreation: (sessionId: string, creationId: string) => Promise<void>;
  createCreation: (sessionId: string, creation: creationApi.CreateCreationRequest) => Promise<Creation>;
  updateCreation: (sessionId: string, creationId: string, updates: creationApi.UpdateCreationRequest) => Promise<void>;
  releaseCreation: (sessionId: string, creationId: string) => Promise<void>;
  loadImpact: (sessionId: string, creationId: string) => Promise<void>;
  reset: () => void;
}

export const useCreationStore = create<CreationState>((set, get) => ({
  creations: [],
  currentCreation: null,
  impact: null,
  isLoading: false,
  error: null,

  loadCreations: async (sessionId: string, filters?: { type?: string; released?: string }) => {
    set({ isLoading: true, error: null });
    try {
      const response = await creationApi.getCreations(
        sessionId,
        filters?.type,
        filters?.released
      );
      set({ creations: response.creations, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load creations', isLoading: false });
    }
  },

  loadCreation: async (sessionId: string, creationId: string) => {
    set({ isLoading: true, error: null });
    try {
      const creation = await creationApi.getCreation(sessionId, creationId);
      set({ currentCreation: creation, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load creation', isLoading: false });
    }
  },

  createCreation: async (sessionId: string, creation: creationApi.CreateCreationRequest) => {
    set({ isLoading: true, error: null });
    try {
      const newCreation = await creationApi.createCreation(sessionId, creation);
      set((state) => ({
        creations: [newCreation, ...state.creations],
        currentCreation: newCreation,
        isLoading: false
      }));
      return newCreation;
    } catch (error: any) {
      set({ error: error.message || 'Failed to create creation', isLoading: false });
      throw error;
    }
  },

  updateCreation: async (sessionId: string, creationId: string, updates: creationApi.UpdateCreationRequest) => {
    set({ isLoading: true, error: null });
    try {
      const updated = await creationApi.updateCreation(sessionId, creationId, updates);
      set((state) => ({
        creations: state.creations.map(c => c.id === creationId ? updated : c),
        currentCreation: state.currentCreation?.id === creationId ? updated : state.currentCreation,
        isLoading: false
      }));
    } catch (error: any) {
      set({ error: error.message || 'Failed to update creation', isLoading: false });
      throw error;
    }
  },

  releaseCreation: async (sessionId: string, creationId: string) => {
    set({ isLoading: true, error: null });
    try {
      await creationApi.releaseCreation(sessionId, creationId);
      // Reload creations to get updated release status
      await get().loadCreations(sessionId);
      set({ isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to release creation', isLoading: false });
      throw error;
    }
  },

  loadImpact: async (sessionId: string, creationId: string) => {
    set({ isLoading: true, error: null });
    try {
      const impact = await creationApi.getCreationImpact(sessionId, creationId);
      set({ impact, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load impact', isLoading: false });
    }
  },

  reset: () => {
    set({
      creations: [],
      currentCreation: null,
      impact: null,
      isLoading: false,
      error: null,
    });
  },
}));

