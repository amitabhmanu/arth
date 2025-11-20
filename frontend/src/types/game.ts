import { WorldStateData } from './worldState';
import { TimeAllocationData } from './time';
import { JournalStateData } from './journal';
import { InsightStateData } from './insights';
import { SynthesisStateData } from './synthesis';
import { InvestigationStateData } from './investigations';

export type GameStateData = {
  currentMentor: string | null;
  currentRegion: string | null; // NEW
  dialogueState: {
    currentSequence: number;
    lastMentorMessage: string | null;
    lastPlayerInput: string | null;
  };
  choices: Choice[];
  relationships: Record<string, any>;
  philosophicalProfile: Record<string, any>;
  worldState: WorldStateData; // Updated from Record<string, any>
  timeAllocation: TimeAllocationData; // NEW
  journalState: JournalStateData; // Phase 4
  insightState: InsightStateData; // Phase 4
  synthesisState: SynthesisStateData; // Phase 4
  investigationState: InvestigationStateData; // Philosophical challenges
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
  current_region_id: string | null; // NEW
  created_at: string;
  updated_at: string;
  last_played_at: string;
};

