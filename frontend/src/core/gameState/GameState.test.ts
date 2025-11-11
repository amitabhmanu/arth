import { describe, it, expect } from 'vitest';
import { GameState } from './GameState';

describe('GameState', () => {
  it('should initialize with default state', () => {
    const gameState = new GameState();
    const state = gameState.getState();
    
    expect(state.currentMentor).toBeNull();
    expect(state.dialogueState.currentSequence).toBe(0);
    expect(state.choices).toEqual([]);
  });

  it('should set current mentor', () => {
    const gameState = new GameState();
    gameState.setCurrentMentor('marcus');
    
    expect(gameState.getCurrentMentor()).toBe('marcus');
  });

  it('should update dialogue state', () => {
    const gameState = new GameState();
    gameState.updateDialogueState(1, 'Hello', 'Hi');
    
    const state = gameState.getState();
    expect(state.dialogueState.currentSequence).toBe(1);
    expect(state.dialogueState.lastMentorMessage).toBe('Hello');
    expect(state.dialogueState.lastPlayerInput).toBe('Hi');
  });

  it('should add choice', () => {
    const gameState = new GameState();
    gameState.addChoice({
      type: 'guided',
      choiceText: 'Option 1',
      context: 'test',
    });
    
    const choices = gameState.getChoices();
    expect(choices).toHaveLength(1);
    expect(choices[0].choiceText).toBe('Option 1');
    expect(choices[0].id).toBeDefined();
    expect(choices[0].timestamp).toBeDefined();
  });

  it('should serialize to JSON', () => {
    const gameState = new GameState();
    gameState.setCurrentMentor('marcus');
    const json = gameState.toJSON();
    
    expect(json).toBeTruthy();
    const parsed = JSON.parse(json);
    expect(parsed.currentMentor).toBe('marcus');
  });

  it('should deserialize from JSON', () => {
    const original = new GameState();
    original.setCurrentMentor('marcus');
    const json = original.toJSON();
    
    const restored = GameState.fromJSON(json);
    expect(restored.getCurrentMentor()).toBe('marcus');
  });
});

