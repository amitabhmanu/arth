import { create } from 'zustand';
import * as lensApi from '@/services/api/lens';
import type { Lens, ActiveLens, LensHistory } from '@/services/api/lens';

interface LensState {
  availableLenses: Lens[];
  activeLens: string | null;
  lensInfo: Lens | null;
  lensHistory: LensHistory | null;
  isLoading: boolean;
  error: string | null;
  
  // Actions
  loadAvailableLenses: () => Promise<void>;
  loadActiveLens: (sessionId: string) => Promise<void>;
  setActiveLens: (sessionId: string, lens: string) => Promise<void>;
  loadLensHistory: (sessionId: string) => Promise<void>;
  reset: () => void;
}

export const useLensStore = create<LensState>((set, get) => ({
  availableLenses: [],
  activeLens: null,
  lensInfo: null,
  lensHistory: null,
  isLoading: false,
  error: null,

  loadAvailableLenses: async () => {
    // Only load if we don't already have lenses
    const currentState = get();
    if (currentState.availableLenses.length > 0) {
      return; // Already loaded
    }
    
    set({ isLoading: true, error: null });
    try {
      const response = await lensApi.getAvailableLenses();
      set({ availableLenses: response.available_lenses, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load available lenses', isLoading: false });
    }
  },

  loadActiveLens: async (sessionId: string) => {
    // Don't set loading state if we're already loading (prevents UI flicker)
    const currentState = get();
    if (currentState.isLoading) {
      return;
    }
    set({ isLoading: true, error: null });
    try {
      const response = await lensApi.getActiveLens(sessionId);
      // Ensure lens_info has the lens field for consistency
      const lensInfo = {
        ...response.lens_info,
        lens: response.active_lens
      };
      set({ 
        activeLens: response.active_lens,
        lensInfo: lensInfo,
        isLoading: false 
      });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load active lens', isLoading: false });
    }
  },

  setActiveLens: async (sessionId: string, lens: string) => {
    set({ isLoading: true, error: null });
    try {
      const response = await lensApi.setActiveLens(sessionId, lens);
      // Ensure lens_info has the lens field for consistency
      const lensInfo = {
        ...response.lens_info,
        lens: response.active_lens
      };
      set({ 
        activeLens: response.active_lens,
        lensInfo: lensInfo,
        isLoading: false 
      });
      // Reload history after switching
      await get().loadLensHistory(sessionId);
    } catch (error: any) {
      set({ error: error.message || 'Failed to set active lens', isLoading: false });
      throw error;
    }
  },

  loadLensHistory: async (sessionId: string) => {
    // Don't set loading state for history - it's not critical
    try {
      const history = await lensApi.getLensHistory(sessionId);
      set({ lensHistory: history });
    } catch (error: any) {
      // Silently fail for history - it's not critical
      console.warn('Failed to load lens history:', error);
      set({ lensHistory: null });
    }
  },

  reset: () => {
    set({
      availableLenses: [],
      activeLens: null,
      lensInfo: null,
      lensHistory: null,
      isLoading: false,
      error: null,
    });
  },
}));

