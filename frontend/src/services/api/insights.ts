import { apiClient } from './client';
import { retryWithBackoff, RETRY_CONFIG } from '@/utils/retry';
import type { Insight } from '@/types/insights';

export type GenerateInsightsRequest = {
  insight_types?: string[];
};

export const insightsApi = {
  async getInsights(
    sessionId: string,
    params?: {
      insight_type?: string;
      viewed?: boolean;
      limit?: number;
      offset?: number;
    }
  ): Promise<{ insights: Insight[]; unviewed_count: number }> {
    return retryWithBackoff(
      async () => {
        const response = await apiClient.instance.get<{ insights: Insight[]; unviewed_count: number }>(
          `/insights/${sessionId}`,
          { params }
        );
        return response.data;
      },
      RETRY_CONFIG.insights.maxRetries,
      RETRY_CONFIG.insights.initialDelay
    );
  },

  async generateInsights(
    sessionId: string,
    request: GenerateInsightsRequest
  ): Promise<{ insights_generated: number; insights: Insight[] }> {
    return retryWithBackoff(
      async () => {
        const response = await apiClient.instance.post<{ insights_generated: number; insights: Insight[] }>(
          `/insights/${sessionId}/generate`,
          request
        );
        return response.data;
      },
      RETRY_CONFIG.insights.maxRetries,
      RETRY_CONFIG.insights.initialDelay
    );
  },

  async markViewed(sessionId: string, insightId: string): Promise<Insight> {
    const response = await apiClient.instance.post<Insight>(
      `/insights/${sessionId}/${insightId}/view`
    );
    return response.data;
  }
};

