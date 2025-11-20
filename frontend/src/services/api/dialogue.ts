import { apiClient } from './client';
import type { DialogueResponse, InteractionRequest, ConceptExplanation, IntentParseResult, DialogueOption } from '@/types/dialogue';

export type StartDialogueRequest = {
  session_id: string;
  mentor_id: string;
  context?: string;
};

export type RespondRequest = {
  session_id: string;
  mentor_id: string;
  player_input: string;
  input_type: 'guided' | 'free_text';
  choice_id?: string;
  sequence_number: number;
};

export type MoreOptionsRequest = {
  session_id: string;
  mentor_id: string;
  sequence_number: number;
};

export type DialogueHistoryItem = {
  id: string;
  mentor_id: string;
  mentor_message: string;
  player_input: string | null;
  input_type: string;
  sequence_number: number;
  created_at: string;
};

export const dialogueApi = {
  async start(request: StartDialogueRequest): Promise<DialogueResponse> {
    const response = await apiClient.instance.post<DialogueResponse>('/dialogue/start', {
      session_id: request.session_id,
      mentor_id: request.mentor_id,
      context: request.context || 'first_meeting',
    });
    return response.data;
  },

  async respond(request: RespondRequest): Promise<DialogueResponse> {
    const response = await apiClient.instance.post<DialogueResponse>('/dialogue/respond', request);
    return response.data;
  },

  async getHistory(
    sessionId: string,
    mentorId?: string,
    limit: number = 50,
    offset: number = 0
  ): Promise<DialogueHistoryItem[]> {
    const params: any = { limit, offset };
    if (mentorId) {
      params.mentor_id = mentorId;
    }
    const response = await apiClient.instance.get<DialogueHistoryItem[]>(
      `/dialogue/${sessionId}/history`,
      { params }
    );
    return response.data;
  },

  async getMoreOptions(request: MoreOptionsRequest): Promise<{ additional_options: DialogueOption[]; sequence_number: number }> {
    const response = await apiClient.instance.post<{ additional_options: DialogueOption[]; sequence_number: number }>(
      '/dialogue/more-options',
      request
    );
    return response.data;
  },

  async initiateInteraction(request: InteractionRequest): Promise<DialogueResponse> {
    const response = await apiClient.instance.post<DialogueResponse>('/dialogue/initiate', request);
    return response.data;
  },

  async explainConcept(request: {
    session_id: string;
    mentor_id: string;
    concept: string;
    complexity_level?: 'beginner' | 'intermediate' | 'advanced';
    sequence_number?: number;
  }): Promise<ConceptExplanation> {
    const response = await apiClient.instance.post<ConceptExplanation>('/dialogue/explain-concept', request);
    return response.data;
  },

  async parseIntent(request: {
    session_id: string;
    mentor_id: string;
    player_input: string;
  }): Promise<IntentParseResult> {
    const response = await apiClient.instance.post<IntentParseResult>('/dialogue/parse-intent', request);
    return response.data;
  },
};

