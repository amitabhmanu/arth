import { apiClient } from './client';

export interface NPC {
  id: string;
  npc_id: string;
  name: string;
  type: string;
  region_id?: string;
  location_id?: string;
  personality: Record<string, any>;
  state: Record<string, any>;
}

export interface CreateNPCRequest {
  npc_id: string;
  name: string;
  npc_type: string;
  region_id?: string;
  location_id?: string;
  personality?: Record<string, any>;
}

export interface SimulateDialogueRequest {
  npc1_id: string;
  npc2_id: string;
  context?: Record<string, any>;
}

export interface NPCDialogue {
  interaction_id: string;
  npc1: { id: string; name: string };
  npc2: { id: string; name: string };
  dialogue: string;
  created_at: string;
}

export interface RelationshipNetwork {
  npcs: NPC[];
  relationships: Array<{
    npc1: { id: string; name: string; type: string };
    npc2: { id: string; name: string; type: string };
    relationship_type: string;
    relationship_level: string;
    relationship_data: Record<string, any>;
  }>;
  total_npcs: number;
  total_relationships: number;
}

export async function getNPCs(
  sessionId: string,
  regionId?: string,
  npcType?: string
): Promise<{ npcs: NPC[]; total: number }> {
  const params = new URLSearchParams();
  if (regionId) params.append('region_id', regionId);
  if (npcType) params.append('npc_type', npcType);
  
  const response = await apiClient.instance.get<{ npcs: NPC[]; total: number }>(
    `/npcs/${sessionId}?${params.toString()}`
  );
  return response.data;
}

export async function createNPC(
  sessionId: string,
  request: CreateNPCRequest
): Promise<NPC> {
  const response = await apiClient.instance.post<NPC>(`/npcs/${sessionId}`, request);
  return response.data;
}

export async function simulateDialogue(
  sessionId: string,
  request: SimulateDialogueRequest
): Promise<NPCDialogue> {
  const response = await apiClient.instance.post<NPCDialogue>(
    `/npcs/${sessionId}/simulate-dialogue`,
    request
  );
  return response.data;
}

export async function getRelationshipNetwork(sessionId: string): Promise<RelationshipNetwork> {
  const response = await apiClient.instance.get<RelationshipNetwork>(`/npcs/${sessionId}/network`);
  return response.data;
}

