import axios from 'axios';
import type { AxiosInstance, AxiosError } from 'axios';
import { tokenStorage } from '../storage/tokenStorage';
import type { APIError } from '@/types/api';

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

class APIClient {
  private client: AxiosInstance;

  constructor() {
    this.client = axios.create({
      baseURL: `${API_URL}/api/v1`,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor to add auth token
    this.client.interceptors.request.use(
      (config) => {
        const token = tokenStorage.getToken();
        if (token) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        return config;
      },
      (error) => {
        return Promise.reject(error);
      }
    );

    // Response interceptor for error handling
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError) => {
        if (error.response) {
          // Server responded with error
          const apiError: APIError = {
            status: error.response.status,
            message: (error.response.data as any)?.detail || error.message,
            data: error.response.data,
          };
          return Promise.reject(apiError);
        } else if (error.request) {
          // Request made but no response
          const apiError: APIError = {
            status: 0,
            message: 'Network error. Please check your connection.',
            data: null,
          };
          return Promise.reject(apiError);
        } else {
          // Something else happened
          const apiError: APIError = {
            status: 0,
            message: error.message || 'An unexpected error occurred',
            data: null,
          };
          return Promise.reject(apiError);
        }
      }
    );
  }

  get instance(): AxiosInstance {
    return this.client;
  }
}

export const apiClient = new APIClient();

