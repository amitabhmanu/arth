import type { DialogueMessage, DialogueOption, DialogueContext } from '@/types/dialogue';

export class DialogueEngine {
  /**
   * Process a dialogue response and extract structured data
   */
  processDialogueResponse(
    mentorMessage: string,
    options: DialogueOption[],
    sequence: number
  ): DialogueMessage {
    return {
      id: crypto.randomUUID(),
      mentorMessage,
      options,
      sequence,
      timestamp: new Date().toISOString(),
      playerInput: null,
    };
  }

  /**
   * Validate player input
   */
  validateInput(input: string, inputType: 'guided' | 'free_text'): boolean {
    if (inputType === 'guided') {
      // Guided inputs should match one of the provided options
      return input.length > 0;
    }
    // Free text validation (min length, max length)
    return input.length >= 3 && input.length <= 500;
  }

  /**
   * Build dialogue context for API calls
   */
  buildContext(
    sessionId: string,
    mentorId: string,
    history: DialogueMessage[],
    currentSequence: number
  ): DialogueContext {
    return {
      sessionId,
      mentorId,
      conversationHistory: history.map(msg => ({
        mentorMessage: msg.mentorMessage,
        playerInput: msg.playerInput || null,
        sequence: msg.sequence,
      })),
      currentSequence,
    };
  }
}

