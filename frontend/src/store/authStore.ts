import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { User } from '@/types/api';
import { tokenStorage } from '@/services/storage/tokenStorage';

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
  
  login: (username: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string) => Promise<void>;
  logout: () => void;
  clearError: () => void;
  setError: (error: string) => void;
  setUser: (user: User, token: string) => void;
  handleOAuthCallback: (token: string) => Promise<void>;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,

      setUser: (user, token) => {
        tokenStorage.setToken(token);
        set({
          user,
          token,
          isAuthenticated: true,
          error: null,
        });
      },

      login: async (username, password) => {
        set({ isLoading: true, error: null });
        try {
          const { authApi } = await import('@/services/api/auth');
          const response = await authApi.login({ username, password });
          tokenStorage.setToken(response.access_token);
          set({
            user: response.user,
            token: response.access_token,
            isAuthenticated: true,
            isLoading: false,
          });
        } catch (error: any) {
          set({
            error: error.message || 'Login failed',
            isLoading: false,
            isAuthenticated: false,
          });
          throw error;
        }
      },

      register: async (username, email, password) => {
        set({ isLoading: true, error: null });
        try {
          const { authApi } = await import('@/services/api/auth');
          const response = await authApi.register({ username, email, password });
          tokenStorage.setToken(response.access_token);
          set({
            user: response.user,
            token: response.access_token,
            isAuthenticated: true,
            isLoading: false,
          });
        } catch (error: any) {
          set({
            error: error.message || 'Registration failed',
            isLoading: false,
            isAuthenticated: false,
          });
          throw error;
        }
      },

      logout: () => {
        tokenStorage.removeToken();
        set({
          user: null,
          token: null,
          isAuthenticated: false,
          error: null,
        });
      },

      clearError: () => set({ error: null }),
      setError: (error: string) => set({ error }),

      handleOAuthCallback: async (token: string) => {
        set({ isLoading: true, error: null });
        try {
          // Decode token to get user info
          const payload = JSON.parse(atob(token.split('.')[1]));
          const userData: User = {
            id: payload.sub,
            username: payload.username,
            email: payload.email || '',
            created_at: new Date().toISOString()
          };
          
          tokenStorage.setToken(token);
          set({
            user: userData,
            token: token,
            isAuthenticated: true,
            isLoading: false,
            error: null,
          });
        } catch (error: any) {
          set({
            error: error.message || 'Failed to process OAuth token',
            isLoading: false,
            isAuthenticated: false,
          });
          throw error;
        }
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        token: state.token,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
);

