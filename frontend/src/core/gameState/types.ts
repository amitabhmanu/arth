import type { GameStateData, Choice } from '@/types/game';

export type GameStateInterface = {
  getState(): GameStateData;
  setCurrentMentor(mentorId: string | null): void;
  getCurrentMentor(): string | null;
  updateDialogueState(sequence: number, mentorMessage: string, playerInput: string | null): void;
  addChoice(choice: Omit<Choice, 'id' | 'timestamp'>): void;
  getChoices(): Choice[];
  toJSON(): string;
  fromJSON(json: string): GameState;
};

export { GameStateData, Choice };

