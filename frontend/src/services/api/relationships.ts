import { apiClient } from './client';
const client = apiClient.instance;
import type { RelationshipData } from '../../core/relationships/types';

export interface RelationshipUpdateRequest {
  mentor_id: string;
  understanding_delta: number;
  trust_delta: number;
  impact_delta: number;
  trigger: string;
}

export interface RelationshipResponse {
  id: string;
  session_id: string;
  mentor_id: string;
  understanding_level: number;
  trust_level: number;
  impact_level: number;
  relationship_level: number;
  progression_history: Array<{
    level: number;
    timestamp: string;
    trigger: string;
  }>;
  created_at: string;
  updated_at?: string;
  level_changed?: boolean;
}

export async function getRelationships(sessionId: string): Promise<RelationshipData[]> {
  const response = await client.get<{ relationships: RelationshipResponse[] }>(
    `/relationships/${sessionId}`
  );
  
  return response.data.relationships.map(rel => ({
    mentorId: rel.mentor_id,
    understanding: rel.understanding_level,
    trust: rel.trust_level,
    impact: rel.impact_level,
    level: rel.relationship_level as 1 | 2 | 3 | 4,
    lastUpdated: rel.updated_at || rel.created_at,
    progressionHistory: rel.progression_history.map(h => ({
      level: h.level as 1 | 2 | 3 | 4,
      timestamp: h.timestamp,
      trigger: h.trigger
    }))
  }));
}

export async function getRelationship(sessionId: string, mentorId: string): Promise<RelationshipData | null> {
  try {
    const response = await client.get<RelationshipResponse>(
      `/relationships/${sessionId}/${mentorId}`
    );
    
    const rel = response.data;
    return {
      mentorId: rel.mentor_id,
      understanding: rel.understanding_level,
      trust: rel.trust_level,
      impact: rel.impact_level,
      level: rel.relationship_level as 1 | 2 | 3 | 4,
      lastUpdated: rel.updated_at || rel.created_at,
      progressionHistory: rel.progression_history.map(h => ({
        level: h.level as 1 | 2 | 3 | 4,
        timestamp: h.timestamp,
        trigger: h.trigger
      }))
    };
  } catch (error: any) {
    if (error.response?.status === 404) {
      return null;
    }
    throw error;
  }
}

export async function updateRelationship(
  sessionId: string,
  mentorId: string,
  deltas: {
    understanding_delta: number;
    trust_delta: number;
    impact_delta: number;
    trigger: string;
  }
): Promise<RelationshipData> {
  const response = await client.post<RelationshipResponse>(
    `/relationships/${sessionId}/update`,
    {
      mentor_id: mentorId,
      ...deltas
    }
  );
  
  const rel = response.data;
  return {
    mentorId: rel.mentor_id,
    understanding: rel.understanding_level,
    trust: rel.trust_level,
    impact: rel.impact_level,
    level: rel.relationship_level as 1 | 2 | 3 | 4,
    lastUpdated: rel.updated_at || rel.created_at,
    progressionHistory: rel.progression_history.map(h => ({
      level: h.level as 1 | 2 | 3 | 4,
      timestamp: h.timestamp,
      trigger: h.trigger
    }))
  };
}

