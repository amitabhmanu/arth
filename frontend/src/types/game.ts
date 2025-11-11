export type GameStateData = {
  currentMentor: string | null;
  dialogueState: {
    currentSequence: number;
    lastMentorMessage: string | null;
    lastPlayerInput: string | null;
  };
  choices: Choice[];
  relationships: Record<string, any>;
  philosophicalProfile: Record<string, any>;
  worldState: Record<string, any>;
};

export type Choice = {
  id: string;
  type: 'guided' | 'free_text';
  choiceText: string;
  timestamp: string;
  context: string;
};

export type GameSession = {
  id: string;
  session_name: string;
  game_state: GameStateData;
  current_mentor_id: string | null;
  created_at: string;
  updated_at: string;
  last_played_at: string;
};

