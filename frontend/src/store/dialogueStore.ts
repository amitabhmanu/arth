import { create } from 'zustand';
import type { DialogueMessage, DialogueResponse } from '@/types/dialogue';

interface DialogueStore {
  dialogueHistory: DialogueMessage[];
  currentMessage: DialogueResponse | null;
  isLoading: boolean;
  error: string | null;

  addMessage: (message: DialogueMessage) => void;
  updateMessage: (id: string, updates: Partial<DialogueMessage>) => void;
  setCurrentMessage: (message: DialogueResponse | null) => void;
  setLoading: (loading: boolean) => void;
  setError: (error: string | null) => void;
  clearHistory: () => void;
  loadHistory: (messages: DialogueMessage[]) => void;
}

export const useDialogueStore = create<DialogueStore>((set) => ({
  dialogueHistory: [],
  currentMessage: null,
  isLoading: false,
  error: null,

  addMessage: (message) => {
    set((state) => ({
      dialogueHistory: [...state.dialogueHistory, message],
    }));
  },

  updateMessage: (id, updates) => {
    set((state) => ({
      dialogueHistory: state.dialogueHistory.map((msg) =>
        msg.id === id ? { ...msg, ...updates } : msg
      ),
    }));
  },

  setCurrentMessage: (message) => {
    set({ currentMessage: message });
  },

  setLoading: (loading) => {
    set({ isLoading: loading });
  },

  setError: (error) => {
    set({ error });
  },

  clearHistory: () => {
    set({
      dialogueHistory: [],
      currentMessage: null,
      error: null,
    });
  },

  loadHistory: (messages) => {
    set({
      dialogueHistory: messages,
    });
  },
}));

