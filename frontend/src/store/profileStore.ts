import { create } from 'zustand';
import { PhilosophicalProfile } from '@/core/profile/PhilosophicalProfile';
import type { PhilosophicalProfileData } from '@/core/profile/types';
import * as profileApi from '@/services/api/profile';

interface ProfileStore {
  profile: PhilosophicalProfile | null;
  isLoading: boolean;
  error: string | null;

  loadProfile: (sessionId: string) => Promise<void>;
  updateProfile: (updates: Partial<PhilosophicalProfileData>) => void;
  getProfile: () => PhilosophicalProfileData | null;
  reset: () => void;
}

export const useProfileStore = create<ProfileStore>((set, get) => ({
  profile: null,
  isLoading: false,
  error: null,

  loadProfile: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const profileData = await profileApi.getProfile(sessionId);
      const profile = profileData
        ? new PhilosophicalProfile(profileData)
        : new PhilosophicalProfile();
      set({
        profile,
        isLoading: false,
      });
    } catch (error: any) {
      set({
        error: error.message || 'Failed to load profile',
        isLoading: false,
      });
      throw error;
    }
  },

  updateProfile: (updates: Partial<PhilosophicalProfileData>) => {
    const { profile } = get();
    if (!profile) {
      const newProfile = new PhilosophicalProfile(updates as PhilosophicalProfileData);
      set({ profile: newProfile });
      return;
    }

    // Update alignment scores
    if (updates.alignmentScores) {
      Object.entries(updates.alignmentScores).forEach(([tradition, score]) => {
        if (score !== undefined) {
          const current = profile.getProfile().alignmentScores[tradition] || 0;
          profile.updateAlignment(tradition, score - current);
        }
      });
    }

    // Update choice patterns
    if (updates.choicePatterns) {
      updates.choicePatterns.forEach(pattern => {
        profile.addChoicePattern(pattern.pattern, pattern.traditions);
      });
    }

    // Update dominant traditions (handled automatically by updateAlignment)
    // No need to call updateDominantTraditions as it's called in updateAlignment

    set({ profile });
  },

  getProfile: () => {
    const { profile } = get();
    return profile?.getProfile() || null;
  },

  reset: () => {
    set({
      profile: null,
      isLoading: false,
      error: null,
    });
  },
}));

