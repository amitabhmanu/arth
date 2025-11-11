import { apiClient } from './client';
import type { AuthResponse, RegisterRequest, LoginRequest } from '@/types/api';

export const authApi = {
  async register(request: RegisterRequest): Promise<AuthResponse> {
    const response = await apiClient.instance.post<AuthResponse>('/auth/register', request);
    return response.data;
  },

  async login(request: LoginRequest): Promise<AuthResponse> {
    const response = await apiClient.instance.post<AuthResponse>('/auth/login', request);
    return response.data;
  },
};

