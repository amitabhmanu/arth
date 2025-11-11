import { apiClient } from './client';
import type { GameSession } from '@/types/game';

export type CreateSessionRequest = {
  session_name?: string;
};

export type UpdateSessionRequest = {
  session_name?: string;
  game_state?: any;
};

export const sessionsApi = {
  async listSessions(): Promise<Omit<GameSession, 'game_state'>[]> {
    const response = await apiClient.instance.get<Omit<GameSession, 'game_state'>[]>('/sessions');
    return response.data;
  },

  async createSession(sessionName?: string): Promise<GameSession> {
    const response = await apiClient.instance.post<GameSession>('/sessions', {
      session_name: sessionName || 'ARTH',
    });
    return response.data;
  },

  async getSession(sessionId: string): Promise<GameSession> {
    const response = await apiClient.instance.get<GameSession>(`/sessions/${sessionId}`);
    return response.data;
  },

  async updateSession(sessionId: string, updates: UpdateSessionRequest): Promise<GameSession> {
    const response = await apiClient.instance.put<GameSession>(`/sessions/${sessionId}`, updates);
    return response.data;
  },

  async deleteSession(sessionId: string): Promise<void> {
    await apiClient.instance.delete(`/sessions/${sessionId}`);
  },
};

