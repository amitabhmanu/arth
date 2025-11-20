import { describe, it, expect, beforeEach } from 'vitest';
import { TimeManager } from './TimeManager';
import type { TimeAllocationData, Activity } from '@/types/time';

describe('TimeManager', () => {
  let manager: TimeManager;

  beforeEach(() => {
    manager = new TimeManager();
  });

  it('should initialize with default allocation', () => {
    const allocation = manager.getAllocation();
    
    expect(allocation.totalAttentionPoints).toBe(5);
    expect(allocation.usedAttentionPoints).toBe(0);
    expect(allocation.activities).toEqual([]);
  });

  it('should calculate remaining points correctly', () => {
    const allocation = manager.getAllocation();
    allocation.usedAttentionPoints = 2;
    manager.updateAllocation(allocation);
    
    expect(manager.getRemainingPoints()).toBe(3);
  });

  it('should check if activity can be performed', () => {
    expect(manager.canPerformActivity(3)).toBe(true);
    expect(manager.canPerformActivity(5)).toBe(true);
    expect(manager.canPerformActivity(6)).toBe(false);
  });

  it('should allocate activity successfully', () => {
    const activity: Omit<Activity, 'id' | 'timestamp'> = {
      type: 'dialogue',
      cost: 1,
      regionId: 'mountain_monasteries',
      mentorId: 'kenji'
    };

    const success = manager.allocateActivity(activity);
    const allocation = manager.getAllocation();

    expect(success).toBe(true);
    expect(allocation.usedAttentionPoints).toBe(1);
    expect(allocation.activities.length).toBe(1);
  });

  it('should reject activity if insufficient points', () => {
    const allocation = manager.getAllocation();
    allocation.usedAttentionPoints = 5;
    manager.updateAllocation(allocation);

    const activity: Omit<Activity, 'id' | 'timestamp'> = {
      type: 'dialogue',
      cost: 1
    };

    const success = manager.allocateActivity(activity);
    expect(success).toBe(false);
  });

  it('should reset day', () => {
    const allocation = manager.getAllocation();
    allocation.usedAttentionPoints = 3;
    allocation.activities = [{ id: 'act_1', type: 'dialogue', cost: 1, timestamp: new Date().toISOString() }];
    manager.updateAllocation(allocation);

    manager.resetDay();
    const newAllocation = manager.getAllocation();

    expect(newAllocation.usedAttentionPoints).toBe(0);
    expect(newAllocation.activities).toEqual([]);
    expect(newAllocation.totalAttentionPoints).toBe(5);
  });
});

