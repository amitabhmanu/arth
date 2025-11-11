import { create } from 'zustand';
import { GameState } from '@/core/gameState/GameState';
import type { GameSession, GameStateData } from '@/types/game';

interface GameStore {
  currentSession: GameSession | null;
  gameState: GameState | null;
  isLoading: boolean;
  error: string | null;
  isAutoSaving: boolean;
  lastSavedAt: Date | null;

  loadSession: (sessionId: string) => Promise<void>;
  createSession: (sessionName?: string) => Promise<void>;
  saveSession: () => Promise<void>;
  autoSave: () => Promise<void>;
  updateGameState: (updates: Partial<GameStateData>) => void;
  setSession: (session: GameSession) => void;
  clearSession: () => void;
}

export const useGameStore = create<GameStore>((set, get) => ({
  currentSession: null,
  gameState: null,
  isLoading: false,
  error: null,
  isAutoSaving: false,
  lastSavedAt: null,

  setSession: (session) => {
    const gameState = GameState.fromJSON(JSON.stringify(session.game_state));
    set({
      currentSession: session,
      gameState,
      error: null,
    });
  },

  loadSession: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const { sessionsApi } = await import('@/services/api/sessions');
      let session = await sessionsApi.getSession(sessionId);
      
      // Auto-update "New Game" to "ARTH" for existing sessions
      if (session.session_name === 'New Game') {
        session = await sessionsApi.updateSession(sessionId, {
          session_name: 'ARTH',
        });
      }
      
      const gameState = GameState.fromJSON(JSON.stringify(session.game_state));
      set({
        currentSession: session,
        gameState,
        isLoading: false,
      });
    } catch (error: any) {
      set({
        error: error.message || 'Failed to load session',
        isLoading: false,
      });
      throw error;
    }
  },

  createSession: async (sessionName?: string) => {
    set({ isLoading: true, error: null });
    try {
      const { sessionsApi } = await import('@/services/api/sessions');
      const session = await sessionsApi.createSession(sessionName);
      const gameState = GameState.fromJSON(JSON.stringify(session.game_state));
      set({
        currentSession: session,
        gameState,
        isLoading: false,
      });
    } catch (error: any) {
      set({
        error: error.message || 'Failed to create session',
        isLoading: false,
      });
      throw error;
    }
  },

  saveSession: async () => {
    const { currentSession } = get();
    if (!currentSession) return;

    set({ isLoading: true });
    try {
      const { sessionsApi } = await import('@/services/api/sessions');
      
      // Reload the session from backend to get the latest game_state
      // This ensures we save the most up-to-date state including dialogue changes
      const latestSession = await sessionsApi.getSession(currentSession.id);
      const latestGameState = GameState.fromJSON(JSON.stringify(latestSession.game_state));
      
      // Save the latest state
      const updated = await sessionsApi.updateSession(currentSession.id, {
        game_state: latestGameState.getState(),
      });
      
      // Update store with the saved session
      const savedGameState = GameState.fromJSON(JSON.stringify(updated.game_state));
      set({
        currentSession: updated,
        gameState: savedGameState,
        isLoading: false,
        lastSavedAt: new Date(),
      });
    } catch (error: any) {
      set({
        error: error.message || 'Failed to save session',
        isLoading: false,
      });
      throw error;
    }
  },

  autoSave: async () => {
    const { currentSession } = get();
    if (!currentSession) return;

    // Don't auto-save if already saving
    const { isLoading, isAutoSaving } = get();
    if (isLoading || isAutoSaving) return;

    set({ isAutoSaving: true });
    try {
      const { sessionsApi } = await import('@/services/api/sessions');
      
      // Reload the session from backend to get the latest game_state
      const latestSession = await sessionsApi.getSession(currentSession.id);
      const latestGameState = GameState.fromJSON(JSON.stringify(latestSession.game_state));
      
      // Save silently (no user notification)
      const updated = await sessionsApi.updateSession(currentSession.id, {
        game_state: latestGameState.getState(),
      });
      
      // Update store with the saved session
      const savedGameState = GameState.fromJSON(JSON.stringify(updated.game_state));
      set({
        currentSession: updated,
        gameState: savedGameState,
        isAutoSaving: false,
        lastSavedAt: new Date(),
      });
    } catch (error: any) {
      // Silently fail for auto-save (don't show error to user)
      set({ isAutoSaving: false });
      // Could log error for debugging
      console.error('Auto-save failed:', error);
    }
  },

  updateGameState: (updates) => {
    const { gameState } = get();
    if (!gameState) return;

    const currentState = gameState.getState();
    const newState = { ...currentState, ...updates };
    set({ gameState: new GameState(newState) });
  },

  clearSession: () => {
    set({
      currentSession: null,
      gameState: null,
      error: null,
    });
  },
}));

