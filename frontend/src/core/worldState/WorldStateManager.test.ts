import { describe, it, expect, beforeEach } from 'vitest';
import { WorldStateManager } from './WorldStateManager';
import type { WorldStateData, Consequence } from '@/types/worldState';

describe('WorldStateManager', () => {
  let manager: WorldStateManager;

  beforeEach(() => {
    manager = new WorldStateManager();
  });

  it('should initialize with default state', () => {
    const state = manager.getWorldState();
    expect(state.globalState).toEqual({});
    expect(state.consequenceQueue).toEqual([]);
    expect(state.lastUpdated).toBeDefined();
  });

  it('should apply immediate consequence', () => {
    const consequence: Consequence = {
      id: 'cons_1',
      type: 'immediate',
      trigger: 'player_choice',
      effects: [{
        regionId: 'mountain_monasteries',
        changes: { help_given: true }
      }]
    };

    manager.applyConsequence(consequence);
    const state = manager.getWorldState();

    expect(state.globalState['mountain_monasteries']).toBeDefined();
    expect(state.globalState['mountain_monasteries'].help_given).toBe(true);
    expect(state.consequenceQueue.length).toBe(0);
  });

  it('should queue delayed consequence', () => {
    const consequence: Consequence = {
      id: 'cons_2',
      type: 'short_term',
      trigger: 'player_choice',
      effects: [{
        regionId: 'mountain_monasteries',
        changes: { promise_made: true }
      }],
      scheduledFor: new Date(Date.now() + 86400000).toISOString()
    };

    manager.applyConsequence(consequence);
    const state = manager.getWorldState();

    expect(state.consequenceQueue.length).toBe(1);
    expect(state.consequenceQueue[0].id).toBe('cons_2');
  });

  it('should process ready consequences from queue', () => {
    const pastTime = new Date(Date.now() - 3600000).toISOString();
    const consequence: Consequence = {
      id: 'cons_3',
      type: 'short_term',
      trigger: 'player_choice',
      effects: [{
        regionId: 'mountain_monasteries',
        changes: { promise_fulfilled: true }
      }],
      scheduledFor: pastTime
    };

    manager.applyConsequence(consequence);
    manager.processConsequenceQueue();
    const state = manager.getWorldState();

    expect(state.consequenceQueue.length).toBe(0);
    expect(state.globalState['mountain_monasteries']?.promise_fulfilled).toBe(true);
  });

  it('should not process future consequences', () => {
    const futureTime = new Date(Date.now() + 86400000).toISOString();
    const consequence: Consequence = {
      id: 'cons_4',
      type: 'short_term',
      trigger: 'player_choice',
      effects: [{
        regionId: 'mountain_monasteries',
        changes: { promise_fulfilled: true }
      }],
      scheduledFor: futureTime
    };

    manager.applyConsequence(consequence);
    manager.processConsequenceQueue();
    const state = manager.getWorldState();

    expect(state.consequenceQueue.length).toBe(1);
    expect(state.globalState['mountain_monasteries']?.promise_fulfilled).toBeUndefined();
  });
});

