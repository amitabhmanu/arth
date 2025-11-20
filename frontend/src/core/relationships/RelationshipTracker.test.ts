import { describe, it, expect, beforeEach } from 'vitest';
import { RelationshipTracker } from './RelationshipTracker';
import type { RelationshipData } from './types';

describe('RelationshipTracker', () => {
  let tracker: RelationshipTracker;

  beforeEach(() => {
    tracker = new RelationshipTracker();
  });

  describe('Initialization', () => {
    it('should initialize with empty relationships', () => {
      const relationships = tracker.getAllRelationships();
      expect(relationships).toHaveLength(0);
    });

    it('should initialize with existing relationships', () => {
      const initial: RelationshipData[] = [
        {
          mentorId: 'marcus',
          understanding: 45,
          trust: 38,
          impact: 42,
          level: 2,
          lastUpdated: '2025-01-10T10:00:00Z',
          progressionHistory: []
        }
      ];
      tracker = new RelationshipTracker(initial);
      const relationships = tracker.getAllRelationships();
      expect(relationships).toHaveLength(1);
      expect(relationships[0].mentorId).toBe('marcus');
      expect(relationships[0].level).toBe(2);
    });

    it('should initialize with multiple relationships', () => {
      const initial: RelationshipData[] = [
        {
          mentorId: 'marcus',
          understanding: 45,
          trust: 38,
          impact: 42,
          level: 2,
          lastUpdated: '2025-01-10T10:00:00Z',
          progressionHistory: []
        },
        {
          mentorId: 'kenji',
          understanding: 30,
          trust: 25,
          impact: 28,
          level: 1,
          lastUpdated: '2025-01-10T10:00:00Z',
          progressionHistory: []
        }
      ];
      tracker = new RelationshipTracker(initial);
      const relationships = tracker.getAllRelationships();
      expect(relationships).toHaveLength(2);
    });
  });

  describe('getRelationship', () => {
    it('should return null for non-existent relationship', () => {
      const relationship = tracker.getRelationship('marcus');
      expect(relationship).toBeNull();
    });

    it('should return relationship when it exists', () => {
      tracker.updateRelationship('marcus', 10, 8, 12);
      const relationship = tracker.getRelationship('marcus');
      expect(relationship).not.toBeNull();
      expect(relationship?.mentorId).toBe('marcus');
      expect(relationship?.understanding).toBe(10);
    });
  });

  describe('getAllRelationships', () => {
    it('should return empty array when no relationships', () => {
      const relationships = tracker.getAllRelationships();
      expect(relationships).toEqual([]);
    });

    it('should return all relationships', () => {
      tracker.updateRelationship('marcus', 10, 8, 12);
      tracker.updateRelationship('kenji', 15, 10, 14);
      const relationships = tracker.getAllRelationships();
      expect(relationships).toHaveLength(2);
    });
  });

  describe('updateRelationship', () => {
    it('should create new relationship if none exists', () => {
      const relationship = tracker.updateRelationship('marcus', 10, 8, 12);
      expect(relationship).not.toBeNull();
      expect(relationship.mentorId).toBe('marcus');
      expect(relationship.understanding).toBe(10);
      expect(relationship.trust).toBe(8);
      expect(relationship.impact).toBe(12);
    });

    it('should update existing relationship values', () => {
      tracker.updateRelationship('marcus', 10, 8, 12);
      const relationship = tracker.updateRelationship('marcus', 5, 3, 4);
      expect(relationship.understanding).toBe(15);
      expect(relationship.trust).toBe(11);
      expect(relationship.impact).toBe(16);
    });

    it('should clamp values to 0-100 range', () => {
      tracker.updateRelationship('marcus', 95, 95, 95);
      const relationship = tracker.updateRelationship('marcus', 10, 10, 10);
      expect(relationship.understanding).toBe(100);
      expect(relationship.trust).toBe(100);
      expect(relationship.impact).toBe(100);
    });

    it('should clamp negative values to 0', () => {
      tracker.updateRelationship('marcus', 10, 10, 10);
      const relationship = tracker.updateRelationship('marcus', -20, -20, -20);
      expect(relationship.understanding).toBe(0);
      expect(relationship.trust).toBe(0);
      expect(relationship.impact).toBe(0);
    });
  });

  describe('calculateLevel', () => {
    it('should calculate level 1 for average < 26', () => {
      const level = tracker.calculateLevel({
        understanding: 20,
        trust: 20,
        impact: 20
      });
      expect(level).toBe(1);
    });

    it('should calculate level 2 for average 26-50', () => {
      const level = tracker.calculateLevel({
        understanding: 30,
        trust: 30,
        impact: 30
      });
      expect(level).toBe(2);
    });

    it('should calculate level 3 for average 51-75', () => {
      const level = tracker.calculateLevel({
        understanding: 60,
        trust: 60,
        impact: 60
      });
      expect(level).toBe(3);
    });

    it('should calculate level 4 for average >= 76', () => {
      const level = tracker.calculateLevel({
        understanding: 80,
        trust: 80,
        impact: 80
      });
      expect(level).toBe(4);
    });

    it('should calculate level at boundary 26', () => {
      // Average = 25.67 -> Level 1
      const level1 = tracker.calculateLevel({
        understanding: 25,
        trust: 25,
        impact: 27
      });
      expect(level1).toBe(1);

      // Average = 26.67 -> Level 2
      const level2 = tracker.calculateLevel({
        understanding: 26,
        trust: 26,
        impact: 28
      });
      expect(level2).toBe(2);
    });

    it('should calculate level at boundary 51', () => {
      // Average = 50.67 -> Level 2
      const level2 = tracker.calculateLevel({
        understanding: 50,
        trust: 50,
        impact: 52
      });
      expect(level2).toBe(2);

      // Average = 51.67 -> Level 3
      const level3 = tracker.calculateLevel({
        understanding: 51,
        trust: 51,
        impact: 53
      });
      expect(level3).toBe(3);
    });

    it('should calculate level at boundary 76', () => {
      // Average = 75.67 -> Level 3
      const level3 = tracker.calculateLevel({
        understanding: 75,
        trust: 75,
        impact: 77
      });
      expect(level3).toBe(3);

      // Average = 76.67 -> Level 4
      const level4 = tracker.calculateLevel({
        understanding: 76,
        trust: 76,
        impact: 78
      });
      expect(level4).toBe(4);
    });
  });

  describe('Level Progression', () => {
    it('should track progression history on level change', () => {
      tracker.updateRelationship('marcus', 20, 20, 20); // Level 1
      const rel1 = tracker.getRelationship('marcus');
      expect(rel1?.progressionHistory).toHaveLength(1); // Initial entry
      expect(rel1?.progressionHistory[0].level).toBe(1);

      tracker.updateRelationship('marcus', 10, 10, 10); // Level 2
      const rel2 = tracker.getRelationship('marcus');
      expect(rel2?.progressionHistory).toHaveLength(2);
      expect(rel2?.progressionHistory[1].level).toBe(2);
    });

    it('should not add to progression history when level unchanged', () => {
      tracker.updateRelationship('marcus', 20, 20, 20); // Level 1
      const rel1 = tracker.getRelationship('marcus');
      const initialHistoryLength = rel1?.progressionHistory.length || 0;

      tracker.updateRelationship('marcus', 2, 2, 2); // Still Level 1
      const rel2 = tracker.getRelationship('marcus');
      expect(rel2?.progressionHistory.length).toBe(initialHistoryLength);
    });

    it('should track multiple level progressions', () => {
      tracker.updateRelationship('marcus', 20, 20, 20); // Level 1 (avg = 20)
      tracker.updateRelationship('marcus', 10, 10, 10); // Level 2 (avg = 30, >= 26)
      tracker.updateRelationship('marcus', 25, 25, 25); // Level 3 (avg = 55, >= 51)
      
      const relationship = tracker.getRelationship('marcus');
      expect(relationship?.progressionHistory).toHaveLength(3);
      expect(relationship?.progressionHistory[0].level).toBe(1);
      expect(relationship?.progressionHistory[1].level).toBe(2);
      expect(relationship?.progressionHistory[2].level).toBe(3);
    });

    it('should include timestamp in progression history', () => {
      tracker.updateRelationship('marcus', 20, 20, 20);
      tracker.updateRelationship('marcus', 10, 10, 10);
      
      const relationship = tracker.getRelationship('marcus');
      expect(relationship?.progressionHistory[1].timestamp).toBeDefined();
      expect(relationship?.progressionHistory[1].timestamp).toMatch(/^\d{4}-\d{2}-\d{2}T/);
    });
  });

  describe('createDefault', () => {
    it('should create default relationship with level 1', () => {
      const defaultRel = tracker.createDefault('marcus');
      expect(defaultRel.mentorId).toBe('marcus');
      expect(defaultRel.understanding).toBe(0);
      expect(defaultRel.trust).toBe(0);
      expect(defaultRel.impact).toBe(0);
      expect(defaultRel.level).toBe(1);
    });

    it('should include initial progression history entry', () => {
      const defaultRel = tracker.createDefault('marcus');
      expect(defaultRel.progressionHistory).toHaveLength(1);
      expect(defaultRel.progressionHistory[0].level).toBe(1);
      expect(defaultRel.progressionHistory[0].trigger).toBe('initial_meeting');
    });

    it('should store default relationship in tracker', () => {
      tracker.createDefault('marcus');
      const relationship = tracker.getRelationship('marcus');
      expect(relationship).not.toBeNull();
      expect(relationship?.mentorId).toBe('marcus');
    });
  });

  describe('Edge Cases', () => {
    it('should handle zero values', () => {
      const relationship = tracker.updateRelationship('marcus', 0, 0, 0);
      expect(relationship.understanding).toBe(0);
      expect(relationship.trust).toBe(0);
      expect(relationship.impact).toBe(0);
      expect(relationship.level).toBe(1);
    });

    it('should handle maximum values', () => {
      const relationship = tracker.updateRelationship('marcus', 100, 100, 100);
      expect(relationship.understanding).toBe(100);
      expect(relationship.trust).toBe(100);
      expect(relationship.impact).toBe(100);
      expect(relationship.level).toBe(4);
    });

    it('should handle negative deltas correctly', () => {
      tracker.updateRelationship('marcus', 50, 50, 50);
      const relationship = tracker.updateRelationship('marcus', -30, -30, -30);
      expect(relationship.understanding).toBe(20);
      expect(relationship.trust).toBe(20);
      expect(relationship.impact).toBe(20);
    });

    it('should handle large positive deltas with clamping', () => {
      tracker.updateRelationship('marcus', 50, 50, 50);
      const relationship = tracker.updateRelationship('marcus', 100, 100, 100);
      expect(relationship.understanding).toBe(100);
      expect(relationship.trust).toBe(100);
      expect(relationship.impact).toBe(100);
    });

    it('should handle multiple updates in sequence', () => {
      tracker.updateRelationship('marcus', 10, 10, 10);
      tracker.updateRelationship('marcus', 5, 5, 5);
      tracker.updateRelationship('marcus', 3, 3, 3);
      
      const relationship = tracker.getRelationship('marcus');
      expect(relationship?.understanding).toBe(18);
      expect(relationship?.trust).toBe(18);
      expect(relationship?.impact).toBe(18);
    });
  });

  describe('Multiple Relationships', () => {
    it('should track multiple mentors independently', () => {
      tracker.updateRelationship('marcus', 30, 30, 30);
      tracker.updateRelationship('kenji', 40, 40, 40);
      tracker.updateRelationship('sage', 50, 50, 50);

      const marcus = tracker.getRelationship('marcus');
      const kenji = tracker.getRelationship('kenji');
      const sage = tracker.getRelationship('sage');

      expect(marcus?.understanding).toBe(30);
      expect(kenji?.understanding).toBe(40);
      expect(sage?.understanding).toBe(50);
    });

    it('should update relationships independently', () => {
      tracker.updateRelationship('marcus', 30, 30, 30);
      tracker.updateRelationship('kenji', 40, 40, 40);
      
      tracker.updateRelationship('marcus', 10, 10, 10);
      
      const marcus = tracker.getRelationship('marcus');
      const kenji = tracker.getRelationship('kenji');

      expect(marcus?.understanding).toBe(40);
      expect(kenji?.understanding).toBe(40); // Unchanged
    });
  });
});

