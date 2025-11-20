import { create } from 'zustand';
import type { PhilosophicalInvestigation, InvestigationDefinition, InvestigationStateData } from '@/types/investigations';
import { investigationsApi } from '@/services/api/investigations';
import { useToastStore } from '@/store/toastStore';

interface InvestigationStore {
  state: InvestigationStateData;
  isLoading: boolean;
  error: string | null;

  loadAvailable: (sessionId: string, region?: string, observations?: string[]) => Promise<void>;
  loadDiscovered: (sessionId: string, completed?: boolean) => Promise<void>;
  discoverInvestigation: (sessionId: string, investigationId: string) => Promise<PhilosophicalInvestigation | null>;
  getInvestigation: (sessionId: string, investigationId: string) => Promise<PhilosophicalInvestigation | null>;
  progressInvestigation: (sessionId: string, investigationId: string, stage: number, playerResponse?: string, mentorPerspectivesViewed?: string[]) => Promise<PhilosophicalInvestigation | null>;
  getMentorPerspectives: (sessionId: string, investigationId: string, stage: number, mentorId?: string) => Promise<Record<string, string>>;
  setActiveInvestigation: (investigation: PhilosophicalInvestigation | null) => void;
  reset: () => void;
}

const initialState: InvestigationStateData = {
  discovered: [],
  available: [],
  active: null,
};

export const useInvestigationStore = create<InvestigationStore>((set, get) => ({
  state: initialState,
  isLoading: false,
  error: null,

  loadAvailable: async (sessionId: string, region?: string, observations?: string[]) => {
    set({ isLoading: true, error: null });
    try {
      const available = await investigationsApi.getAvailable(sessionId, region, observations);
      set((state) => ({
        state: {
          ...state.state,
          available,
        },
        isLoading: false,
      }));
    } catch (error: any) {
      // Silently fail for optional investigation loading - don't show toast
      // This is a non-critical feature that shouldn't interrupt the user experience
      const errorMessage = error.message || 'Failed to load available investigations';
      set({
        error: errorMessage,
        isLoading: false,
        state: {
          ...get().state,
          available: [], // Set empty array on error
        },
      });
      // Only log to console for debugging, don't show toast
      console.warn('Failed to load available investigations:', errorMessage);
    }
  },

  loadDiscovered: async (sessionId: string, completed?: boolean) => {
    // Prevent concurrent requests
    const currentState = get();
    if (currentState.isLoading) {
      return;
    }
    
    set({ isLoading: true, error: null });
    try {
      const discovered = await investigationsApi.getDiscovered(sessionId, completed);
      set((state) => ({
        state: {
          ...state.state,
          discovered,
        },
        isLoading: false,
      }));
    } catch (error: any) {
      set({
        error: error.message || 'Failed to load discovered investigations',
        isLoading: false,
      });
      useToastStore.getState().showToast('Failed to load discovered investigations', 'error');
    }
  },

  discoverInvestigation: async (sessionId: string, investigationId: string) => {
    set({ isLoading: true, error: null });
    try {
      const investigation = await investigationsApi.discover(sessionId, { investigation_id: investigationId });
      
      set((state) => ({
        state: {
          ...state.state,
          discovered: [...state.state.discovered, investigation],
          available: state.state.available.filter((inv) => inv.investigation_id !== investigationId),
        },
        isLoading: false,
      }));
      
      useToastStore.getState().showToast(`Discovered: ${investigation.title}`, 'success');
      return investigation;
    } catch (error: any) {
      set({
        error: error.message || 'Failed to discover investigation',
        isLoading: false,
      });
      useToastStore.getState().showToast('Failed to discover investigation', 'error');
      return null;
    }
  },

  getInvestigation: async (sessionId: string, investigationId: string) => {
    set({ isLoading: true, error: null });
    try {
      const investigation = await investigationsApi.getInvestigation(sessionId, investigationId);
      set({ isLoading: false });
      return investigation;
    } catch (error: any) {
      set({
        error: error.message || 'Failed to get investigation',
        isLoading: false,
      });
      return null;
    }
  },

  progressInvestigation: async (sessionId: string, investigationId: string, stage: number, playerResponse?: string, mentorPerspectivesViewed?: string[]) => {
    set({ isLoading: true, error: null });
    try {
      const investigation = await investigationsApi.progressInvestigation(sessionId, investigationId, {
        stage,
        player_response: playerResponse,
        mentor_perspectives_viewed: mentorPerspectivesViewed,
      });
      
      // Update discovered list
      set((state) => ({
        state: {
          ...state.state,
          discovered: state.state.discovered.map((inv) =>
            inv.investigation_id === investigationId ? investigation : inv
          ),
          active: state.state.active?.investigation_id === investigationId ? investigation : state.state.active,
        },
        isLoading: false,
      }));
      
      return investigation;
    } catch (error: any) {
      set({
        error: error.message || 'Failed to progress investigation',
        isLoading: false,
      });
      useToastStore.getState().showToast('Failed to progress investigation', 'error');
      return null;
    }
  },

  getMentorPerspectives: async (sessionId: string, investigationId: string, stage: number, mentorId?: string) => {
    try {
      return await investigationsApi.getMentorPerspectives(sessionId, investigationId, stage, mentorId);
    } catch (error: any) {
      set({ error: error.message || 'Failed to get mentor perspectives' });
      return {};
    }
  },

  setActiveInvestigation: (investigation: PhilosophicalInvestigation | null) => {
    set((state) => ({
      state: {
        ...state.state,
        active: investigation,
      },
    }));
  },

  reset: () => {
    set({
      state: initialState,
      isLoading: false,
      error: null,
    });
  },
}));

