import { create } from 'zustand';
import * as npcApi from '@/services/api/npcs';
import type { NPC, RelationshipNetwork, NPCDialogue } from '@/services/api/npcs';

interface NPCState {
  npcs: NPC[];
  network: RelationshipNetwork | null;
  isLoading: boolean;
  error: string | null;
  
  // Actions
  loadNPCs: (sessionId: string, filters?: { regionId?: string; npcType?: string }) => Promise<void>;
  createNPC: (sessionId: string, npc: npcApi.CreateNPCRequest) => Promise<NPC>;
  simulateDialogue: (sessionId: string, npc1Id: string, npc2Id: string, context?: Record<string, any>) => Promise<NPCDialogue>;
  loadNetwork: (sessionId: string) => Promise<void>;
  reset: () => void;
}

export const useNPCStore = create<NPCState>((set, get) => ({
  npcs: [],
  network: null,
  isLoading: false,
  error: null,

  loadNPCs: async (sessionId: string, filters?: { regionId?: string; npcType?: string }) => {
    set({ isLoading: true, error: null });
    try {
      const response = await npcApi.getNPCs(sessionId, filters?.regionId, filters?.npcType);
      set({ npcs: response.npcs, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load NPCs', isLoading: false });
    }
  },

  createNPC: async (sessionId: string, npc: npcApi.CreateNPCRequest) => {
    set({ isLoading: true, error: null });
    try {
      const newNPC = await npcApi.createNPC(sessionId, npc);
      set((state) => ({
        npcs: [...state.npcs, newNPC],
        isLoading: false
      }));
      return newNPC;
    } catch (error: any) {
      set({ error: error.message || 'Failed to create NPC', isLoading: false });
      throw error;
    }
  },

  simulateDialogue: async (sessionId: string, npc1Id: string, npc2Id: string, context?: Record<string, any>) => {
    set({ isLoading: true, error: null });
    try {
      const dialogue = await npcApi.simulateDialogue(sessionId, {
        npc1_id: npc1Id,
        npc2_id: npc2Id,
        context
      });
      // Reload network to reflect relationship changes
      await get().loadNetwork(sessionId);
      set({ isLoading: false });
      return dialogue;
    } catch (error: any) {
      set({ error: error.message || 'Failed to simulate dialogue', isLoading: false });
      throw error;
    }
  },

  loadNetwork: async (sessionId: string) => {
    // Prevent concurrent requests - if already loading, return early
    const currentState = get();
    if (currentState.isLoading) {
      return;
    }
    
    set({ isLoading: true, error: null });
    try {
      const network = await npcApi.getRelationshipNetwork(sessionId);
      set({ network, isLoading: false });
    } catch (error: any) {
      set({ error: error.message || 'Failed to load network', isLoading: false });
    }
  },

  reset: () => {
    set({
      npcs: [],
      network: null,
      isLoading: false,
      error: null,
    });
  },
}));

