export type JournalEntryType = 'auto' | 'player' | 'reflection' | 'synthesis';

export type JournalEntryCategory = 'dialogue' | 'choice' | 'reflection' | 'insight' | 'synthesis' | 'philosophical_investigation' | 'general';

/**
 * Represents a journal entry in the game.
 * Entries can be auto-generated, player-created, reflection-based, or synthesis-related.
 */
export interface JournalEntry {
  id: string;
  entry_type: JournalEntryType;
  title: string;
  content: string;
  metadata: {
    mentorId?: string;
    regionId?: string;
    choiceId?: string;
    dialogueSequence?: number;
  };
  tags: string[];
  category: JournalEntryCategory | null;
  created_at: string;
  updated_at?: string;
}

export interface ReflectionPrompt {
  id: string;
  journal_entry_id: string | null;
  prompt_text: string;
  player_response: string | null;
  answered: boolean;
  created_at: string;
  answered_at: string | null;
}

export interface JournalStateData {
  entries: JournalEntry[];
  lastEntryDate: string | null;
  totalEntries: number;
  categories: Record<string, number>;
}

