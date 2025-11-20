import { apiClient } from './client';

export interface Questline {
  id: string;
  title: string;
  description: string;
  mentor_id?: string;
  region_id?: string;
  questline_type: 'mentor' | 'regional' | 'multi_mentor';
  relationship_level_required?: number;
  beats?: Array<{
    id: string;
    title: string;
    description: string;
    requirements?: Record<string, any>;
  }>;
}

export interface QuestlineBeat {
  id: string;
  title: string;
  description: string;
  dialogue?: string;
  choices?: Array<{
    id: string;
    text: string;
    consequences?: Record<string, any>;
  }>;
  requirements?: Record<string, any>;
  next_beat_id?: string;
}

export async function getAvailableQuestlines(
  sessionId: string,
  filters?: { mentorId?: string; regionId?: string }
): Promise<{ questlines: Questline[]; total: number }> {
  const params = new URLSearchParams();
  if (filters?.mentorId) params.append('mentor_id', filters.mentorId);
  if (filters?.regionId) params.append('region_id', filters.regionId);
  
  const response = await apiClient.instance.get<{ questlines: Questline[]; total: number }>(
    `/questlines/${sessionId}/available?${params.toString()}`
  );
  return response.data;
}

export async function getMentorQuestlines(
  sessionId: string,
  mentorId: string
): Promise<{ mentor_id: string; relationship_level: number; questlines: Questline[] }> {
  const response = await apiClient.instance.get<{ mentor_id: string; relationship_level: number; questlines: Questline[] }>(
    `/questlines/${sessionId}/mentor/${mentorId}`
  );
  return response.data;
}

export async function getRegionalQuestlines(
  sessionId: string,
  regionId: string
): Promise<{ region_id: string; questlines: Questline[] }> {
  const response = await apiClient.instance.get<{ region_id: string; questlines: Questline[] }>(
    `/questlines/${sessionId}/regional/${regionId}`
  );
  return response.data;
}

export async function getMultiMentorQuestlines(
  sessionId: string
): Promise<{ questlines: Questline[] }> {
  const response = await apiClient.instance.get<{ questlines: Questline[] }>(
    `/questlines/${sessionId}/multi-mentor`
  );
  return response.data;
}

export async function getQuestlineBeat(
  sessionId: string,
  questlineId: string,
  beatId?: string,
  questlineType?: 'mentor' | 'regional' | 'multi_mentor',
  mentorId?: string,
  regionId?: string
): Promise<QuestlineBeat> {
  const params = new URLSearchParams();
  if (beatId) params.append('beat_id', beatId);
  if (questlineType) params.append('questline_type', questlineType);
  if (mentorId) params.append('mentor_id', mentorId);
  if (regionId) params.append('region_id', regionId);
  
  const response = await apiClient.instance.get<QuestlineBeat>(
    `/questlines/${sessionId}/beat/${questlineId}?${params.toString()}`
  );
  return response.data;
}


