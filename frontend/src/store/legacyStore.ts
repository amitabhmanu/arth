import { create } from 'zustand';
import * as legacyApi from '@/services/api/legacy';
import type { LegacyItem, LegacyImpactSummary, LegacyImpact } from '@/services/api/legacy';

interface LegacyState {
  legacyItems: LegacyItem[];
  currentLegacy: LegacyItem | null;
  impactSummary: LegacyImpactSummary | null;
  currentImpact: LegacyImpact | null;
  isLoading: boolean;
  error: string | null;
  
  // Actions
  loadLegacy: (sessionId: string, filters?: { type?: string; min_persistence?: number }) => Promise<void>;
  loadLegacyItem: (sessionId: string, legacyId: string) => Promise<void>;
  trackLegacy: (sessionId: string, legacy: legacyApi.TrackLegacyRequest) => Promise<void>;
  loadImpactSummary: (sessionId: string) => Promise<void>;
  loadImpact: (sessionId: string, legacyId: string) => Promise<void>;
  recalculatePersistence: (sessionId: string) => Promise<void>;
  calculateMutation: (sessionId: string, legacyId: string, timePassedDays?: number) => Promise<void>;
  reset: () => void;
}

export const useLegacyStore = create<LegacyState>((set, get) => ({
  legacyItems: [],
  currentLegacy: null,
  impactSummary: null,
  currentImpact: null,
  isLoading: false,
  error: null,

  loadLegacy: async (sessionId: string, filters?: { type?: string; min_persistence?: number }) => {
    set({ isLoading: true, error: null });
    try {
      const response = await legacyApi.getLegacy(
        sessionId,
        filters?.type,
        filters?.min_persistence
      );
      set({ legacyItems: response.legacy_items, isLoading: false, error: null });
    } catch (error: any) {
      // Only set error if it's a critical failure (not just empty results)
      const errorMessage = error.message || 'Failed to load legacy';
      if (errorMessage.includes('UUID') || errorMessage.includes('Invalid')) {
        // Don't show UUID validation errors - they're likely from invalid navigation
        console.warn('Legacy load error (non-critical):', errorMessage);
        set({ legacyItems: [], isLoading: false, error: null });
      } else {
        set({ error: errorMessage, isLoading: false });
      }
    }
  },

  loadLegacyItem: async (sessionId: string, legacyId: string) => {
    // Validate legacyId is a valid UUID format before making the request
    const uuidRegex = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i;
    if (!legacyId || !uuidRegex.test(legacyId)) {
      set({ 
        error: `Invalid legacy ID: ${legacyId}`, 
        isLoading: false,
        currentLegacy: null
      });
      return;
    }

    set({ isLoading: true, error: null });
    try {
      const legacy = await legacyApi.getLegacyItem(sessionId, legacyId);
      set({ currentLegacy: legacy, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load legacy item', isLoading: false, currentLegacy: null });
    }
  },

  trackLegacy: async (sessionId: string, legacy: legacyApi.TrackLegacyRequest) => {
    set({ isLoading: true, error: null });
    try {
      await legacyApi.trackLegacy(sessionId, legacy);
      // Reload legacy list
      await get().loadLegacy(sessionId);
      set({ isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to track legacy', isLoading: false });
      throw error;
    }
  },

  loadImpactSummary: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const summary = await legacyApi.getLegacyImpact(sessionId);
      set({ impactSummary: summary, isLoading: false });
    } catch (error: any) {
      // Silently fail for impact summary - it's not critical for the main view
      console.warn('Failed to load impact summary:', error);
      set({ impactSummary: null, isLoading: false });
    }
  },

  loadImpact: async (sessionId: string, legacyId: string) => {
    set({ isLoading: true, error: null });
    try {
      const impact = await legacyApi.measureLegacyImpact(sessionId, legacyId);
      set({ currentImpact: impact, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load impact', isLoading: false });
    }
  },

  recalculatePersistence: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const result = await legacyApi.recalculatePersistence(sessionId);
      // Reload legacy to show updated scores
      await get().loadLegacy(sessionId);
      set({ isLoading: false });
      return result;
    } catch (error: any) {
      set({ error: error.message || 'Failed to recalculate persistence', isLoading: false });
      throw error;
    }
  },

  calculateMutation: async (sessionId: string, legacyId: string, timePassedDays: number = 30) => {
    set({ isLoading: true, error: null });
    try {
      await legacyApi.calculateMutation(sessionId, legacyId, timePassedDays);
      // Reload legacy item
      await get().loadLegacyItem(sessionId, legacyId);
      set({ isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to calculate mutation', isLoading: false });
      throw error;
    }
  },

  reset: () => {
    set({
      legacyItems: [],
      currentLegacy: null,
      impactSummary: null,
      currentImpact: null,
      isLoading: false,
      error: null,
    });
  },
}));

