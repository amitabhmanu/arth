import { create } from 'zustand';
import type { MentorPerspective } from '@/types/dialogue';
import { viewpointsApi } from '@/services/api/viewpoints';

interface ViewpointStore {
  perspectives: MentorPerspective[];
  isLoading: boolean;
  error: string | null;
  topic: string;

  loadPerspectives: (
    sessionId: string,
    topic: string,
    mentorIds: string[],
    currentMentorId?: string
  ) => Promise<void>;
  clearPerspectives: () => void;
  setTopic: (topic: string) => void;
}

export const useViewpointStore = create<ViewpointStore>((set, get) => ({
  perspectives: [],
  isLoading: false,
  error: null,
  topic: '',

  loadPerspectives: async (
    sessionId: string,
    topic: string,
    mentorIds: string[],
    currentMentorId?: string
  ) => {
    set({ isLoading: true, error: null, topic });
    
    try {
      const response = await viewpointsApi.getPerspectives(sessionId, {
        topic,
        mentor_ids: mentorIds,
        current_mentor_id: currentMentorId,
      });
      
      set({
        perspectives: response.perspectives,
        isLoading: false,
        error: null,
      });
    } catch (error: any) {
      set({
        error: error.message || 'Failed to load perspectives',
        isLoading: false,
        perspectives: [],
      });
    }
  },

  clearPerspectives: () => {
    set({
      perspectives: [],
      error: null,
      topic: '',
    });
  },

  setTopic: (topic: string) => {
    set({ topic });
  },
}));

