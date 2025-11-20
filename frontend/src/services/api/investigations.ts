import { apiClient } from './client';
import type { PhilosophicalInvestigation, InvestigationDefinition } from '@/types/investigations';

export interface DiscoverInvestigationRequest {
  investigation_id: string;
}

export interface ProgressInvestigationRequest {
  stage: number;
  player_response?: string;
  mentor_perspectives_viewed?: string[];
}

export const investigationsApi = {
  getAvailable: async (sessionId: string, region?: string, observations?: string[]) => {
    const params = new URLSearchParams();
    if (region) params.append('region', region);
    if (observations && observations.length > 0) {
      params.append('observations', observations.join(','));
    }
    
    const response = await apiClient.instance.get<{ available_investigations: InvestigationDefinition[] }>(
      `/investigations/${sessionId}/available?${params.toString()}`
    );
    return response.data.available_investigations;
  },

  getDiscovered: async (sessionId: string, completed?: boolean) => {
    const params = new URLSearchParams();
    if (completed !== undefined) {
      params.append('completed', completed.toString());
    }
    
    const response = await apiClient.instance.get<{ discovered_investigations: PhilosophicalInvestigation[] }>(
      `/investigations/${sessionId}/discovered?${params.toString()}`
    );
    return response.data.discovered_investigations;
  },

  discover: async (sessionId: string, request: DiscoverInvestigationRequest) => {
    const response = await apiClient.instance.post<{ investigation: PhilosophicalInvestigation; message: string }>(
      `/investigations/${sessionId}/discover`,
      request
    );
    return response.data.investigation;
  },

  getInvestigation: async (sessionId: string, investigationId: string) => {
    const response = await apiClient.instance.get<{ investigation: PhilosophicalInvestigation }>(
      `/investigations/${sessionId}/${investigationId}`
    );
    return response.data.investigation;
  },

  progressInvestigation: async (sessionId: string, investigationId: string, request: ProgressInvestigationRequest) => {
    const response = await apiClient.instance.post<{ investigation: PhilosophicalInvestigation; message: string }>(
      `/investigations/${sessionId}/${investigationId}/progress`,
      request
    );
    return response.data.investigation;
  },

  getMentorPerspectives: async (sessionId: string, investigationId: string, stage: number, mentorId?: string) => {
    const params = new URLSearchParams();
    params.append('stage', stage.toString());
    if (mentorId) params.append('mentor_id', mentorId);
    
    const response = await apiClient.instance.get<{ perspectives: Record<string, string> }>(
      `/investigations/${sessionId}/${investigationId}/mentor-perspectives?${params.toString()}`
    );
    return response.data.perspectives;
  },

  generateHint: async (sessionId: string, investigationId: string, hintLevel?: 'subtle' | 'moderate' | 'explicit', regionId?: string, locationId?: string) => {
    const params = new URLSearchParams();
    if (regionId) params.append('region_id', regionId);
    if (locationId) params.append('location_id', locationId);
    
    const response = await apiClient.instance.post<{
      hint: string;
      hint_level: string;
      investigation_id: string;
      message: string;
    }>(
      `/investigations/${sessionId}/hint?${params.toString()}`,
      {
        investigation_id: investigationId,
        hint_level: hintLevel || 'moderate'
      }
    );
    return response.data;
  },

  getDiscoveryHistory: async (sessionId: string, investigationId: string) => {
    const response = await apiClient.instance.get<{
      investigation_id: string;
      discovery_history: Array<{
        id: string;
        discovery_type: string;
        discovery_data: Record<string, any>;
        hint_level?: string;
        was_successful?: boolean;
        created_at: string;
      }>;
    }>(
      `/investigations/${sessionId}/${investigationId}/discovery-history`
    );
    return response.data;
  },

  recordDiscoveryAttempt: async (sessionId: string, investigationId: string, attemptType: string, attemptData: Record<string, any>) => {
    const response = await apiClient.instance.post<{
      investigation_id: string;
      discovery_type: string;
      message: string;
      hint_provided?: boolean;
    }>(
      `/investigations/${sessionId}/discovery-attempt`,
      {
        investigation_id: investigationId,
        discovery_type: attemptType,
        attempt_context: attemptData
      }
    );
    return response.data;
  },
};

