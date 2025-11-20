import { create } from 'zustand';
import type { SynthesisCrisis, SynthesisStateData } from '@/types/synthesis';
import * as synthesisApi from '@/services/api/synthesis';
import { useToastStore } from '@/store/toastStore';

interface SynthesisStore {
  activeCrises: SynthesisCrisis[];
  resolvedCrises: SynthesisCrisis[];
  synthesisScore: number;
  isLoading: boolean;
  error: string | null;

  loadCrises: (sessionId: string, resolved?: boolean) => Promise<void>;
  checkTrigger: (sessionId: string) => Promise<{ should_trigger: boolean; crisis_id?: string }>;
  resolveCrisis: (sessionId: string, crisisId: string, resolution: synthesisApi.ResolveCrisisRequest) => Promise<void>;
  getSynthesisState: () => SynthesisStateData;
  reset: () => void;
}

export const useSynthesisStore = create<SynthesisStore>((set, get) => ({
  activeCrises: [],
  resolvedCrises: [],
  synthesisScore: 0,
  isLoading: false,
  error: null,

  loadCrises: async (sessionId: string, resolved?: boolean) => {
    set({ isLoading: true, error: null });
    try {
      const response = await synthesisApi.synthesisApi.getCrises(sessionId, { resolved });
      if (resolved) {
        set({
          resolvedCrises: response.crises,
          isLoading: false,
        });
      } else {
        set({
          activeCrises: response.crises,
          isLoading: false,
        });
      }
    } catch (error: any) {
      set({
        error: error.message || 'Failed to load crises',
        isLoading: false,
      });
      throw error;
    }
  },

  checkTrigger: async (sessionId: string) => {
    try {
      const response = await synthesisApi.synthesisApi.checkTrigger(sessionId);
      if (response.should_trigger && response.crisis_id) {
        // Reload active crises to get the new one
        await get().loadCrises(sessionId, false);
      }
      return response;
    } catch (error: any) {
      set({
        error: error.message || 'Failed to check trigger',
      });
      throw error;
    }
  },

  resolveCrisis: async (sessionId: string, crisisId: string, resolution: synthesisApi.ResolveCrisisRequest) => {
    // Optimistic update: move crisis to resolved immediately
    const { activeCrises, resolvedCrises, synthesisScore } = get();
    const crisis = activeCrises.find(c => c.id === crisisId);
    
    if (crisis) {
      const optimisticResolved = {
        ...crisis,
        player_resolution: {
          ...resolution,
          synthesis_score: 0, // Temporary, will be updated from server
          evaluation: undefined
        },
        resolved_at: new Date().toISOString()
      };

      set({
        activeCrises: activeCrises.filter(c => c.id !== crisisId),
        resolvedCrises: [...resolvedCrises, optimisticResolved],
      });
    }
    
    try {
      const response = await synthesisApi.synthesisApi.resolveCrisis(sessionId, crisisId, resolution);
      const { resolvedCrises: currentResolvedCrises } = get();
      
      // Update with server response
      const updatedResolvedCrises = currentResolvedCrises.map(c =>
        c.id === crisisId
          ? {
              ...c,
              player_resolution: {
                ...resolution,
                synthesis_score: response.synthesis_score,
                evaluation: response.evaluation
              }
            }
          : c
      );

      set({
        resolvedCrises: updatedResolvedCrises,
        synthesisScore: response.synthesis_score,
      });
      
      useToastStore.getState().showToast(
        `Crisis resolved! Synthesis score: ${Math.round(response.synthesis_score)}/100`,
        'success',
        6000
      );
    } catch (error: any) {
      // Rollback optimistic update
      if (crisis) {
        set({
          activeCrises: [...activeCrises, crisis],
          resolvedCrises: resolvedCrises.filter(c => c.id !== crisisId),
          synthesisScore: synthesisScore,
        });
      }
      set({
        error: error.message || 'Failed to resolve crisis',
      });
      useToastStore.getState().showToast('Failed to resolve crisis', 'error');
      throw error;
    }
  },

  getSynthesisState: () => {
    const { activeCrises, resolvedCrises, synthesisScore } = get();
    return {
      activeCrises,
      resolvedCrises,
      synthesisScore
    };
  },

  reset: () => {
    set({
      activeCrises: [],
      resolvedCrises: [],
      synthesisScore: 0,
      isLoading: false,
      error: null,
    });
  },
}));

