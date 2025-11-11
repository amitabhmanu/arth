import { describe, it, expect } from 'vitest';
import { DialogueEngine } from './DialogueEngine';
import type { DialogueMessage } from '@/types/dialogue';

describe('DialogueEngine', () => {
  const engine = new DialogueEngine();

  it('should process dialogue response', () => {
    const message = engine.processDialogueResponse(
      'Hello there',
      [{ id: '1', type: 'guided', text: 'Hi' }],
      1
    );
    
    expect(message.mentorMessage).toBe('Hello there');
    expect(message.options).toHaveLength(1);
    expect(message.sequence).toBe(1);
    expect(message.id).toBeDefined();
  });

  it('should validate guided input', () => {
    expect(engine.validateInput('Option 1', 'guided')).toBe(true);
    expect(engine.validateInput('', 'guided')).toBe(false);
  });

  it('should validate free text input', () => {
    expect(engine.validateInput('Valid text', 'free_text')).toBe(true);
    expect(engine.validateInput('Hi', 'free_text')).toBe(false); // Too short
    expect(engine.validateInput('a'.repeat(501), 'free_text')).toBe(false); // Too long
  });

  it('should build context', () => {
    const history: DialogueMessage[] = [
      {
        id: '1',
        mentorMessage: 'Hello',
        playerInput: 'Hi',
        options: [],
        sequence: 1,
        timestamp: new Date().toISOString(),
      },
    ];
    
    const context = engine.buildContext('session-1', 'marcus', history, 2);
    
    expect(context.sessionId).toBe('session-1');
    expect(context.mentorId).toBe('marcus');
    expect(context.conversationHistory).toHaveLength(1);
    expect(context.currentSequence).toBe(2);
  });
});

