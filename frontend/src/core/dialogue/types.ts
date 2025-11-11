import type { DialogueMessage, DialogueOption, DialogueContext } from '@/types/dialogue';

export type DialogueEngineInterface = {
  processDialogueResponse(
    mentorMessage: string,
    options: DialogueOption[],
    sequence: number
  ): DialogueMessage;
  validateInput(input: string, inputType: 'guided' | 'free_text'): boolean;
  buildContext(
    sessionId: string,
    mentorId: string,
    history: DialogueMessage[],
    currentSequence: number
  ): DialogueContext;
};

export { DialogueMessage, DialogueOption, DialogueContext };

