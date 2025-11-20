export type DialogueMessage = {
  id: string;
  mentorMessage: string;
  playerInput: string | null;
  options: DialogueOption[];
  sequence: number;
  timestamp: string;
};

export type DialogueOption = {
  id: string;
  type: 'guided' | 'free_text';
  text: string;
  description?: string;
};

export type DialogueResponse = {
  dialogue_id: string;
  mentor_message: string;
  options: DialogueOption[];
  sequence_number: number;
  relationship_update?: {
    understanding_delta: number;
    trust_delta: number;
    impact_delta: number;
    level_changed: boolean;
  };
  profile_update?: {
    alignment_changes: Record<string, number>;
  };
  relationship_context?: {
    mentor_id: string;
    relationship_level: number;
    understanding: number;
    trust: number;
    impact: number;
  };
  metadata: {
    mentor_id: string;
    tokens_used?: number;
    cached: boolean;
    response_time_ms?: number;
  };
};

export type DialogueContext = {
  sessionId: string;
  mentorId: string;
  conversationHistory: Array<{
    mentorMessage: string;
    playerInput: string | null;
    sequence: number;
  }>;
  currentSequence: number;
};

export type InteractionType =
  | 'ask_question'
  | 'request_teaching'
  | 'share_experience'
  | 'challenge'
  | 'request_story'
  | 'request_practice'
  | 'compare_perspectives'
  | 'request_clarification'
  | 'express_doubt'
  | 'request_reflection_time'
  | 'change_subject'
  | 'request_observe'
  | 'request_help'
  | 'express_gratitude'
  | 'request_meet_later'
  | 'explain_concept'
  | 'request_multiple_perspectives';

export type ComplexityLevel = 'beginner' | 'intermediate' | 'advanced';

export type ConceptExplanation = {
  explanation: string;
  complexity_level: ComplexityLevel;
  follow_up_questions: string[];
  related_concepts: string[];
  understanding_boost: number;
  sequence_number: number;
};

export type InteractionRequest = {
  session_id: string;
  mentor_id: string;
  interaction_type: InteractionType;
  player_input: string;
  extracted_data?: Record<string, any>;
  sequence_number?: number;
};

export type IntentParseResult = {
  interaction_type: InteractionType | 'general_dialogue';
  confidence: number;
  extracted_data: Record<string, any>;
  reasoning: string;
};

export type InteractionCategory = {
  name: string;
  interactions: Array<{
    type: InteractionType;
    label: string;
    description: string;
    example: string;
    minRelationshipLevel?: number;
  }>;
};

export type ViewpointRequest = {
  topic: string;
  mentor_ids: string[];
  current_mentor_id?: string;
};

export type MentorPerspective = {
  mentor_id: string;
  mentor_name: string;
  mentor_title: string;
  perspective: string;
  relationship_level: number;
  understanding: number;
  trust: number;
};

export type ViewpointsResponse = {
  perspectives: MentorPerspective[];
};

