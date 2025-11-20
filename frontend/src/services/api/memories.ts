import { apiClient } from './client';
import type { Memory, CreateMemoryRequest, UpdateMemoryRequest, MemoriesResponse, MemoryStats } from '@/types/memories';

export const memoriesApi = {
  /**
   * Create a new memory
   */
  async createMemory(sessionId: string, request: CreateMemoryRequest): Promise<Memory> {
    const response = await apiClient.instance.post<Memory>(
      `/memories/${sessionId}`,
      request
    );
    return response.data;
  },

  /**
   * Get all memories for a session
   */
  async getMemories(
    sessionId: string,
    options?: {
      memory_type?: string;
      source_type?: string;
      significance_score?: string;
      limit?: number;
      offset?: number;
    }
  ): Promise<MemoriesResponse> {
    const params = new URLSearchParams();
    if (options?.memory_type) params.append('memory_type', options.memory_type);
    if (options?.source_type) params.append('source_type', options.source_type);
    if (options?.significance_score) params.append('significance_score', options.significance_score);
    if (options?.limit) params.append('limit', options.limit.toString());
    if (options?.offset) params.append('offset', options.offset.toString());

    const response = await apiClient.instance.get<MemoriesResponse>(
      `/memories/${sessionId}${params.toString() ? `?${params.toString()}` : ''}`
    );
    return response.data;
  },

  /**
   * Get a single memory by ID
   */
  async getMemory(sessionId: string, memoryId: string): Promise<Memory> {
    const response = await apiClient.instance.get<Memory>(
      `/memories/${sessionId}/${memoryId}`
    );
    return response.data;
  },

  /**
   * Update a memory
   */
  async updateMemory(
    sessionId: string,
    memoryId: string,
    request: UpdateMemoryRequest
  ): Promise<Memory> {
    const response = await apiClient.instance.put<Memory>(
      `/memories/${sessionId}/${memoryId}`,
      request
    );
    return response.data;
  },

  /**
   * Delete a memory
   */
  async deleteMemory(sessionId: string, memoryId: string): Promise<{ success: boolean; message: string }> {
    const response = await apiClient.instance.delete<{ success: boolean; message: string }>(
      `/memories/${sessionId}/${memoryId}`
    );
    return response.data;
  },

  /**
   * Get memory statistics for a session
   */
  async getMemoryStats(sessionId: string): Promise<MemoryStats> {
    const response = await apiClient.instance.get<MemoryStats>(
      `/memories/${sessionId}/stats`
    );
    return response.data;
  },
};

