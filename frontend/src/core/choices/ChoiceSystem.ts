import type { Choice } from '@/types/game';

export class ChoiceSystem {
  /**
   * Create a choice object
   */
  createChoice(
    type: 'guided' | 'free_text',
    choiceText: string,
    context: string
  ): Omit<Choice, 'id' | 'timestamp'> {
    return {
      type,
      choiceText,
      context,
    };
  }

  /**
   * Validate choice data
   */
  validateChoice(choice: Omit<Choice, 'id' | 'timestamp'>): boolean {
    if (!choice.type || !choice.choiceText) {
      return false;
    }
    
    if (choice.type === 'free_text' && choice.choiceText.length < 3) {
      return false;
    }
    
    return true;
  }
}

