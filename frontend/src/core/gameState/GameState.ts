import type { GameStateData, Choice } from '@/types/game';

export class GameState {
  private state: GameStateData;

  constructor(initialState?: GameStateData) {
    this.state = initialState || this.getDefaultState();
  }

  private getDefaultState(): GameStateData {
    return {
      currentMentor: null,
      currentRegion: null,
      dialogueState: {
        currentSequence: 0,
        lastMentorMessage: null,
        lastPlayerInput: null,
      },
      choices: [],
      relationships: {},
      philosophicalProfile: {},
      worldState: {},
      timeAllocation: {
        currentDate: new Date().toISOString().split('T')[0],
        totalAttentionPoints: 7, // Increased from 5
        usedAttentionPoints: 0,
        activities: [],
        lastReset: new Date().toISOString()
      },
      journalState: {
        entries: [],
        lastEntryDate: null,
        totalEntries: 0,
        categories: {}
      },
      insightState: {
        insights: [],
        lastGenerated: null,
        unviewedCount: 0
      },
      synthesisState: {
        activeCrises: [],
        resolvedCrises: [],
        synthesisScore: 0
      },
      investigationState: {
        discovered: [],
        available: [],
        active: null
      }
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

