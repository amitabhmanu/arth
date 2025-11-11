import { create } from 'zustand';
import { RelationshipTracker } from '@/core/relationships/RelationshipTracker';
import type { RelationshipData } from '@/core/relationships/types';
import * as relationshipsApi from '@/services/api/relationships';

interface RelationshipStore {
  tracker: RelationshipTracker | null;
  isLoading: boolean;
  error: string | null;

  loadRelationships: (sessionId: string) => Promise<void>;
  updateRelationship: (
    sessionId: string,
    mentorId: string,
    deltas: {
      understanding_delta: number;
      trust_delta: number;
      impact_delta: number;
      trigger: string;
    }
  ) => Promise<void>;
  getRelationship: (mentorId: string) => RelationshipData | null;
  getAllRelationships: () => RelationshipData[];
  reset: () => void;
}

export const useRelationshipStore = create<RelationshipStore>((set, get) => ({
  tracker: null,
  isLoading: false,
  error: null,

  loadRelationships: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const relationships = await relationshipsApi.getRelationships(sessionId);
      const tracker = new RelationshipTracker(relationships);
      set({
        tracker,
        isLoading: false,
      });
    } catch (error: any) {
      set({
        error: error.message || 'Failed to load relationships',
        isLoading: false,
      });
      throw error;
    }
  },

  updateRelationship: async (
    sessionId: string,
    mentorId: string,
    deltas: {
      understanding_delta: number;
      trust_delta: number;
      impact_delta: number;
      trigger: string;
    }
  ) => {
    const { tracker } = get();
    if (!tracker) {
      await get().loadRelationships(sessionId);
    }

    try {
      const updated = await relationshipsApi.updateRelationship(sessionId, mentorId, deltas);
      const currentTracker = get().tracker || new RelationshipTracker();
      
      // Update local tracker
      currentTracker.updateRelationship(
        mentorId,
        deltas.understanding_delta,
        deltas.trust_delta,
        deltas.impact_delta
      );

      set({ tracker: currentTracker });
    } catch (error: any) {
      set({
        error: error.message || 'Failed to update relationship',
      });
      throw error;
    }
  },

  getRelationship: (mentorId: string) => {
    const { tracker } = get();
    return tracker?.getRelationship(mentorId) || null;
  },

  getAllRelationships: () => {
    const { tracker } = get();
    return tracker?.getAllRelationships() || [];
  },

  reset: () => {
    set({
      tracker: null,
      isLoading: false,
      error: null,
    });
  },
}));

