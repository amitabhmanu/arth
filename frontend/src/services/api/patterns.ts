import { apiClient } from './client';
import { retryWithBackoff, RETRY_CONFIG } from '@/utils/retry';
import type { PatternAnalysis } from '@/types/insights';

export type AnalyzePatternsRequest = {
  pattern_type: string;
};

export const patternsApi = {
  async getPatterns(
    sessionId: string,
    params?: {
      pattern_type?: string;
    }
  ): Promise<{ patterns: PatternAnalysis[] }> {
    return retryWithBackoff(
      async () => {
        const response = await apiClient.instance.get<{ patterns: PatternAnalysis[] }>(
          `/patterns/${sessionId}`,
          { params }
        );
        return response.data;
      },
      RETRY_CONFIG.patterns.maxRetries,
      RETRY_CONFIG.patterns.initialDelay
    );
  },

  async analyze(
    sessionId: string,
    request: AnalyzePatternsRequest
  ): Promise<PatternAnalysis> {
    const response = await apiClient.instance.post<PatternAnalysis>(
      `/patterns/${sessionId}/analyze`,
      request
    );
    return response.data;
  }
};

