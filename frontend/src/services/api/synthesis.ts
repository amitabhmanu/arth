import { apiClient } from './client';
import { retryWithBackoff, RETRY_CONFIG } from '@/utils/retry';
import type { SynthesisCrisis } from '@/types/synthesis';

export type ResolveCrisisRequest = {
  choice: string;
  reasoning: string;
  synthesis_approach: string;
};

export const synthesisApi = {
  async getCrises(
    sessionId: string,
    params?: {
      resolved?: boolean;
    }
  ): Promise<{ crises: SynthesisCrisis[] }> {
    return retryWithBackoff(
      async () => {
        const response = await apiClient.instance.get<{ crises: SynthesisCrisis[] }>(
          `/synthesis/${sessionId}/crises`,
          { params }
        );
        return response.data;
      },
      RETRY_CONFIG.synthesis.maxRetries,
      RETRY_CONFIG.synthesis.initialDelay
    );
  },

  async checkTrigger(sessionId: string): Promise<{
    should_trigger: boolean;
    crisis_id?: string;
    reason?: string;
  }> {
    return retryWithBackoff(
      async () => {
        const response = await apiClient.instance.post<{
          should_trigger: boolean;
          crisis_id?: string;
          reason?: string;
        }>(`/synthesis/${sessionId}/check-trigger`, {});
        return response.data;
      },
      RETRY_CONFIG.synthesis.maxRetries,
      RETRY_CONFIG.synthesis.initialDelay
    );
  },

  async checkParadoxTrigger(sessionId: string, investigationId?: string): Promise<{
    should_trigger: boolean;
    crisis_id?: string;
    crisis_type?: string;
    crisis_definition_id?: string;
    reason?: string;
  }> {
    const params = investigationId ? { investigation_id: investigationId } : {};
    const response = await apiClient.instance.post<{
      should_trigger: boolean;
      crisis_id?: string;
      crisis_type?: string;
      crisis_definition_id?: string;
      reason?: string;
    }>(`/synthesis/${sessionId}/check-paradox-trigger`, null, { params });
    return response.data;
  },

  async resolveCrisis(
    sessionId: string,
    crisisId: string,
    request: ResolveCrisisRequest
  ): Promise<{
    success: boolean;
    synthesis_score: number;
    evaluation: string;
  }> {
    return retryWithBackoff(
      async () => {
        const response = await apiClient.instance.post<{
          success: boolean;
          synthesis_score: number;
          evaluation: string;
        }>(`/synthesis/${sessionId}/crises/${crisisId}/resolve`, request);
        return response.data;
      },
      RETRY_CONFIG.synthesis.maxRetries,
      RETRY_CONFIG.synthesis.initialDelay
    );
  }
};

