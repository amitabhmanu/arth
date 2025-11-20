import { apiClient } from './client';

export interface Creation {
  id: string;
  creation_type: string;
  title: string;
  description: string;
  content: Record<string, any>;
  metadata: Record<string, any>;
  impact_score: number;
  released: string;
  released_at?: string;
  created_at: string;
  updated_at?: string;
  collaborators?: Array<{
    collaborator_id: string;
    collaborator_type: string;
    contribution: string;
    added_at: string;
  }>;
  version?: string;
  evolution_history?: Array<{
    version: string;
    evolution_type: string;
    evolution_description: string;
    evolved_at: string;
    evolved_by?: string;
  }>;
}

export interface CreateCreationRequest {
  creation_type: string;
  title: string;
  description: string;
  content?: Record<string, any>;
  metadata?: Record<string, any>;
}

export interface UpdateCreationRequest {
  title?: string;
  description?: string;
  content?: Record<string, any>;
  metadata?: Record<string, any>;
}

export interface CreationImpact {
  creation_id: string;
  impact_score: number;
  impacts_count: number;
  impact_analysis?: {
    overall_impact: string;
    interpretation_patterns: string[];
    influence_level: string;
  };
  recent_impacts: Array<{
    npc_id?: string;
    impact_type: string;
    created_at: string;
  }>;
}

export async function getCreations(
  sessionId: string,
  type_filter?: string,
  released?: string,
  limit?: number,
  offset?: number
): Promise<{ creations: Creation[]; total: number }> {
  const params = new URLSearchParams();
  if (type_filter) params.append('type_filter', type_filter);
  if (released) params.append('released', released);
  if (limit) params.append('limit', limit.toString());
  if (offset) params.append('offset', offset.toString());
  
  const response = await apiClient.instance.get<{ creations: Creation[]; total: number }>(
    `/creations/${sessionId}?${params.toString()}`
  );
  return response.data;
}

export async function getCreation(sessionId: string, creationId: string): Promise<Creation> {
  const response = await apiClient.instance.get<Creation>(`/creations/${sessionId}/${creationId}`);
  return response.data;
}

export async function createCreation(
  sessionId: string,
  request: CreateCreationRequest
): Promise<Creation> {
  const response = await apiClient.instance.post<Creation>(`/creations/${sessionId}`, request);
  return response.data;
}

export async function updateCreation(
  sessionId: string,
  creationId: string,
  request: UpdateCreationRequest
): Promise<Creation> {
  const response = await apiClient.instance.put<Creation>(`/creations/${sessionId}/${creationId}`, request);
  return response.data;
}

export async function releaseCreation(
  sessionId: string,
  creationId: string
): Promise<{ id: string; title: string; released: string; released_at: string; message: string }> {
  const response = await apiClient.instance.post<{ id: string; title: string; released: string; released_at: string; message: string }>(
    `/creations/${sessionId}/${creationId}/release`
  );
  return response.data;
}

export async function getCreationImpact(
  sessionId: string,
  creationId: string
): Promise<CreationImpact> {
  const response = await apiClient.instance.get<CreationImpact>(`/creations/${sessionId}/${creationId}/impact`);
  return response.data;
}

export interface AddCollaboratorRequest {
  collaborator_id: string;
  collaborator_type?: string;
  contribution_description?: string;
}

export interface EvolveCreationRequest {
  evolution_description: string;
  evolution_type?: string;
  evolved_by?: string;
  changes?: Record<string, any>;
}

export interface CollaborativeEvolveRequest {
  collaborator_id: string;
  contribution: string;
  changes?: Record<string, any>;
}

export interface EvolutionHistory {
  creation_id: string;
  current_version: string;
  evolution_history: Array<{
    version: string;
    evolution_type: string;
    evolution_description: string;
    evolved_at: string;
    evolved_by?: string;
  }>;
}

export async function addCollaborator(
  sessionId: string,
  creationId: string,
  request: AddCollaboratorRequest
): Promise<Creation> {
  const params = new URLSearchParams();
  params.append('collaborator_id', request.collaborator_id);
  if (request.collaborator_type) params.append('collaborator_type', request.collaborator_type);
  if (request.contribution_description) params.append('contribution_description', request.contribution_description);
  
  const response = await apiClient.instance.post<Creation>(
    `/creations/${sessionId}/${creationId}/collaborator?${params.toString()}`
  );
  return response.data;
}

export async function evolveCreation(
  sessionId: string,
  creationId: string,
  request: EvolveCreationRequest
): Promise<Creation> {
  const response = await apiClient.instance.post<Creation>(
    `/creations/${sessionId}/${creationId}/evolve`,
    request
  );
  return response.data;
}

export async function collaborativeEvolve(
  sessionId: string,
  creationId: string,
  request: CollaborativeEvolveRequest
): Promise<Creation> {
  const response = await apiClient.instance.post<Creation>(
    `/creations/${sessionId}/${creationId}/collaborative-evolve`,
    request
  );
  return response.data;
}

export async function getEvolutionHistory(
  sessionId: string,
  creationId: string
): Promise<EvolutionHistory> {
  const response = await apiClient.instance.get<EvolutionHistory>(
    `/creations/${sessionId}/${creationId}/evolution`
  );
  return response.data;
}

