import type { GameStateData, Choice } from '@/types/game';

export class GameState {
  private state: GameStateData;

  constructor(initialState?: GameStateData) {
    this.state = initialState || this.getDefaultState();
  }

  private getDefaultState(): GameStateData {
    return {
      currentMentor: null,
      dialogueState: {
        currentSequence: 0,
        lastMentorMessage: null,
        lastPlayerInput: null,
      },
      choices: [],
      relationships: {},
      philosophicalProfile: {},
      worldState: {},
    };
  }

  getState(): GameStateData {
    return { ...this.state };
  }

  setCurrentMentor(mentorId: string | null): void {
    this.state.currentMentor = mentorId;
  }

  getCurrentMentor(): string | null {
    return this.state.currentMentor;
  }

  updateDialogueState(
    sequence: number,
    mentorMessage: string,
    playerInput: string | null
  ): void {
    this.state.dialogueState = {
      currentSequence: sequence,
      lastMentorMessage: mentorMessage,
      lastPlayerInput: playerInput,
    };
  }

  addChoice(choice: Omit<Choice, 'id' | 'timestamp'>): void {
    this.state.choices.push({
      id: crypto.randomUUID(),
      type: choice.type,
      choiceText: choice.choiceText,
      timestamp: new Date().toISOString(),
      context: choice.context || '',
    });
  }

  getChoices(): Choice[] {
    return [...this.state.choices];
  }

  toJSON(): string {
    return JSON.stringify(this.state);
  }

  static fromJSON(json: string): GameState {
    const data = JSON.parse(json) as GameStateData;
    return new GameState(data);
  }
}

