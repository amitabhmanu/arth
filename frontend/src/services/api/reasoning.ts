import { apiClient } from './client';
import { retryWithBackoff, RETRY_CONFIG } from '@/utils/retry';
import type { ReasoningAnalysis } from '@/types/reasoning';

export type AnalyzeReasoningRequest = {
  reasoning_text: string;
  choice_id?: string;
  choice_text?: string;
};

export const reasoningApi = {
  async analyze(
    sessionId: string,
    request: AnalyzeReasoningRequest
  ): Promise<ReasoningAnalysis> {
    return retryWithBackoff(
      async () => {
        const response = await apiClient.instance.post<ReasoningAnalysis>(
          `/reasoning/${sessionId}/analyze`,
          request
        );
        return response.data;
      },
      RETRY_CONFIG.reasoning.maxRetries,
      RETRY_CONFIG.reasoning.initialDelay
    );
  }
};

