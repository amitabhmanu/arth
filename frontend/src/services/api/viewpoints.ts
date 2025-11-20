import { apiClient } from './client';
import type { ViewpointRequest, ViewpointsResponse } from '@/types/dialogue';

export const viewpointsApi = {
  async getPerspectives(
    sessionId: string,
    request: ViewpointRequest
  ): Promise<ViewpointsResponse> {
    const response = await apiClient.instance.post<ViewpointsResponse>(
      `/viewpoints/${sessionId}/get-perspectives`,
      request
    );
    return response.data;
  },
};

