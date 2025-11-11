import { describe, it, expect, beforeEach } from 'vitest';
import { PhilosophicalProfile } from './PhilosophicalProfile';
import type { PhilosophicalProfileData } from './types';

describe('PhilosophicalProfile', () => {
  let profile: PhilosophicalProfile;

  beforeEach(() => {
    profile = new PhilosophicalProfile();
  });

  describe('Initialization', () => {
    it('should initialize with empty profile', () => {
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores).toEqual({});
      expect(profileData.choicePatterns).toEqual([]);
      expect(profileData.dominantTraditions).toEqual([]);
    });

    it('should initialize with existing profile', () => {
      const initial: PhilosophicalProfileData = {
        alignmentScores: {
          stoicism: 45,
          buddhism: 30
        },
        choicePatterns: [
          {
            pattern: 'focus_on_control',
            frequency: 2,
            traditions: ['stoicism']
          }
        ],
        dominantTraditions: [
          { tradition: 'stoicism', score: 45 }
        ]
      };
      profile = new PhilosophicalProfile(initial);
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores.stoicism).toBe(45);
      expect(profileData.choicePatterns).toHaveLength(1);
    });
  });

  describe('updateAlignment', () => {
    it('should update alignment score', () => {
      profile.updateAlignment('stoicism', 10);
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores.stoicism).toBe(10);
    });

    it('should add to existing alignment score', () => {
      profile.updateAlignment('stoicism', 10);
      profile.updateAlignment('stoicism', 5);
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores.stoicism).toBe(15);
    });

    it('should clamp alignment scores to 0-100', () => {
      profile.updateAlignment('stoicism', 50);
      profile.updateAlignment('stoicism', 60); // Should clamp to 100
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores.stoicism).toBe(100);
    });

    it('should clamp negative scores to 0', () => {
      profile.updateAlignment('stoicism', 10);
      profile.updateAlignment('stoicism', -20); // Should clamp to 0
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores.stoicism).toBe(0);
    });

    it('should handle multiple traditions', () => {
      profile.updateAlignment('stoicism', 10);
      profile.updateAlignment('buddhism', 15);
      profile.updateAlignment('existentialism', 20);
      
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores.stoicism).toBe(10);
      expect(profileData.alignmentScores.buddhism).toBe(15);
      expect(profileData.alignmentScores.existentialism).toBe(20);
    });

    it('should update lastUpdated timestamp', () => {
      const before = new Date().toISOString();
      profile.updateAlignment('stoicism', 10);
      const profileData = profile.getProfile();
      expect(profileData.lastUpdated).toBeDefined();
      expect(profileData.lastUpdated).toMatch(/^\d{4}-\d{2}-\d{2}T/);
    });
  });

  describe('updateDominantTraditions', () => {
    it('should update dominant traditions after alignment change', () => {
      profile.updateAlignment('stoicism', 45);
      profile.updateAlignment('buddhism', 30);
      profile.updateAlignment('existentialism', 25);
      
      const profileData = profile.getProfile();
      expect(profileData.dominantTraditions).toHaveLength(3);
      expect(profileData.dominantTraditions[0].tradition).toBe('stoicism');
      expect(profileData.dominantTraditions[0].score).toBe(45);
    });

    it('should sort dominant traditions by score descending', () => {
      profile.updateAlignment('buddhism', 50);
      profile.updateAlignment('stoicism', 30);
      profile.updateAlignment('existentialism', 40);
      
      const profileData = profile.getProfile();
      expect(profileData.dominantTraditions[0].tradition).toBe('buddhism');
      expect(profileData.dominantTraditions[0].score).toBe(50);
      expect(profileData.dominantTraditions[1].tradition).toBe('existentialism');
      expect(profileData.dominantTraditions[1].score).toBe(40);
      expect(profileData.dominantTraditions[2].tradition).toBe('stoicism');
      expect(profileData.dominantTraditions[2].score).toBe(30);
    });

    it('should limit dominant traditions to top 3', () => {
      profile.updateAlignment('stoicism', 10);
      profile.updateAlignment('buddhism', 20);
      profile.updateAlignment('existentialism', 30);
      profile.updateAlignment('confucianism', 40);
      
      const profileData = profile.getProfile();
      expect(profileData.dominantTraditions.length).toBeLessThanOrEqual(3);
    });

    it('should update dominant traditions when scores change', () => {
      profile.updateAlignment('stoicism', 50);
      profile.updateAlignment('buddhism', 30);
      
      let profileData = profile.getProfile();
      expect(profileData.dominantTraditions[0].tradition).toBe('stoicism');
      
      profile.updateAlignment('buddhism', 30); // Now 60
      profileData = profile.getProfile();
      expect(profileData.dominantTraditions[0].tradition).toBe('buddhism');
    });
  });

  describe('addChoicePattern', () => {
    it('should add new choice pattern', () => {
      profile.addChoicePattern('focus_on_control', ['stoicism']);
      const profileData = profile.getProfile();
      expect(profileData.choicePatterns).toHaveLength(1);
      expect(profileData.choicePatterns[0].pattern).toBe('focus_on_control');
      expect(profileData.choicePatterns[0].frequency).toBe(1);
      expect(profileData.choicePatterns[0].traditions).toEqual(['stoicism']);
    });

    it('should increment frequency for existing pattern', () => {
      profile.addChoicePattern('focus_on_control', ['stoicism']);
      profile.addChoicePattern('focus_on_control', ['stoicism']);
      const profileData = profile.getProfile();
      expect(profileData.choicePatterns).toHaveLength(1);
      expect(profileData.choicePatterns[0].frequency).toBe(2);
    });

    it('should handle multiple patterns', () => {
      profile.addChoicePattern('focus_on_control', ['stoicism']);
      profile.addChoicePattern('accept_impermanence', ['buddhism']);
      profile.addChoicePattern('create_meaning', ['existentialism']);
      
      const profileData = profile.getProfile();
      expect(profileData.choicePatterns).toHaveLength(3);
    });

    it('should update lastUpdated timestamp', () => {
      profile.addChoicePattern('focus_on_control', ['stoicism']);
      const profileData = profile.getProfile();
      expect(profileData.lastUpdated).toBeDefined();
      expect(profileData.lastUpdated).toMatch(/^\d{4}-\d{2}-\d{2}T/);
    });

    it('should handle patterns with multiple traditions', () => {
      profile.addChoicePattern('balanced_approach', ['stoicism', 'buddhism']);
      const profileData = profile.getProfile();
      expect(profileData.choicePatterns[0].traditions).toEqual(['stoicism', 'buddhism']);
    });
  });

  describe('getProfile', () => {
    it('should return a copy of the profile', () => {
      profile.updateAlignment('stoicism', 10);
      const profileData1 = profile.getProfile();
      const profileData2 = profile.getProfile();
      
      expect(profileData1).not.toBe(profileData2);
      expect(profileData1.alignmentScores).not.toBe(profileData2.alignmentScores);
    });

    it('should return current state', () => {
      profile.updateAlignment('stoicism', 10);
      profile.updateAlignment('buddhism', 20);
      profile.addChoicePattern('focus_on_control', ['stoicism']);
      
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores.stoicism).toBe(10);
      expect(profileData.alignmentScores.buddhism).toBe(20);
      expect(profileData.choicePatterns).toHaveLength(1);
    });
  });

  describe('Edge Cases', () => {
    it('should handle zero alignment scores', () => {
      profile.updateAlignment('stoicism', 0);
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores.stoicism).toBe(0);
    });

    it('should handle maximum alignment scores', () => {
      profile.updateAlignment('stoicism', 100);
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores.stoicism).toBe(100);
    });

    it('should handle negative deltas correctly', () => {
      profile.updateAlignment('stoicism', 50);
      profile.updateAlignment('stoicism', -20);
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores.stoicism).toBe(30);
    });

    it('should handle large positive deltas with clamping', () => {
      profile.updateAlignment('stoicism', 50);
      profile.updateAlignment('stoicism', 100); // Should clamp to 100
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores.stoicism).toBe(100);
    });

    it('should handle empty pattern list', () => {
      const profileData = profile.getProfile();
      expect(profileData.choicePatterns).toEqual([]);
    });

    it('should handle pattern with zero frequency', () => {
      profile.addChoicePattern('test_pattern', ['stoicism']);
      const profileData = profile.getProfile();
      expect(profileData.choicePatterns[0].frequency).toBe(1);
    });
  });

  describe('Integration', () => {
    it('should update dominant traditions when alignment changes', () => {
      profile.updateAlignment('stoicism', 50);
      profile.updateAlignment('buddhism', 30);
      
      let profileData = profile.getProfile();
      expect(profileData.dominantTraditions[0].tradition).toBe('stoicism');
      
      profile.updateAlignment('buddhism', 30); // Now 60
      profileData = profile.getProfile();
      expect(profileData.dominantTraditions[0].tradition).toBe('buddhism');
      expect(profileData.dominantTraditions[0].score).toBe(60);
    });

    it('should maintain consistency across multiple updates', () => {
      profile.updateAlignment('stoicism', 10);
      profile.addChoicePattern('focus_on_control', ['stoicism']);
      profile.updateAlignment('buddhism', 20);
      profile.addChoicePattern('accept_impermanence', ['buddhism']);
      
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores.stoicism).toBe(10);
      expect(profileData.alignmentScores.buddhism).toBe(20);
      expect(profileData.choicePatterns).toHaveLength(2);
      expect(profileData.dominantTraditions).toHaveLength(2);
    });
  });
});

