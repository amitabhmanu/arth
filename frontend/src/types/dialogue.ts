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

