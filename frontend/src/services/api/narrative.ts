import { apiClient } from './client';

export interface DisruptionTrigger {
  id: string;
  name: string;
  description: string;
  prompt: string;
  variations: string[];
  philosophical_implications: Record<string, string>;
}

export interface Act1Status {
  act1_completed: boolean;
  journey_begun: boolean;
  disruption_triggered: boolean;
  current_trigger: DisruptionTrigger | null;
  progress: {
    mentors_met: number;
    dialogue_exchanges: number;
    relationships: Array<{
      mentor_id: string;
      relationship_level: number;
    }>;
  };
  completion_requirements: Record<string, any>;
  requirements_met: Record<string, boolean>;
}

export interface TriggerDisruptionRequest {
  trigger_id?: string;
  player_response?: string;
}

export interface CompleteAct1Request {
  confirm?: boolean;
}

export interface Act1Transition {
  transition_narrative: {
    intro: string;
    reflection: string;
    transition_moment: string;
    outro: string;
  };
  celebration: {
    title: string;
    message: string;
    achievements: string[];
  };
  unlocks: {
    regions: string;
    mentors: string;
    systems: string[];
  };
}

export async function getDisruptionTriggers(): Promise<DisruptionTrigger[]> {
  const response = await apiClient.get<{ triggers: DisruptionTrigger[] }>('/narrative/disruption-triggers');
  return response.triggers;
}

export async function getAct1Status(sessionId: string): Promise<Act1Status> {
  const response = await apiClient.get<Act1Status>(`/narrative/${sessionId}/act1-status`);
  return response;
}

export async function triggerDisruption(
  sessionId: string,
  request: TriggerDisruptionRequest
): Promise<{ success: boolean; trigger: DisruptionTrigger; message: string }> {
  const response = await apiClient.post<{ success: boolean; trigger: DisruptionTrigger; message: string }>(
    `/narrative/${sessionId}/trigger-disruption`,
    request
  );
  return response;
}

export async function completeAct1(
  sessionId: string,
  request: CompleteAct1Request = { confirm: true }
): Promise<{ success: boolean; message: string; transition: any; unlocks: string[] }> {
  const response = await apiClient.post<{ success: boolean; message: string; transition: any; unlocks: string[] }>(
    `/narrative/${sessionId}/complete-act1`,
    request
  );
  return response;
}
