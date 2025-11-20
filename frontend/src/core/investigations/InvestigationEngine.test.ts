import { describe, it, expect } from 'vitest';
import { InvestigationEngine } from './InvestigationEngine';
import type { InvestigationDefinition, PhilosophicalInvestigation, InvestigationStage } from '@/types/investigations';

describe('InvestigationEngine', () => {
  const engine = new InvestigationEngine();

  describe('checkDiscoveryTriggers', () => {
    const availableInvestigations: InvestigationDefinition[] = [
      {
        investigation_id: 'ship_of_theseus',
        title: 'The Ship of Theseus',
        category: 'paradox',
        challenge_type: 'paradox',
        description: 'A classic identity paradox',
        discovery_trigger: {
          region: 'stoic_plains',
          observation_keywords: ['ship', 'change', 'identity'],
          relationship_level: '>= 1',
          prerequisite_investigations: []
        },
        stages: []
      },
      {
        investigation_id: 'trolley_problem',
        title: 'The Trolley Problem',
        category: 'ethical_dilemma',
        challenge_type: 'ethical_dilemma',
        description: 'A moral dilemma',
        discovery_trigger: {
          region: 'ethical_plains',  // Different region
          observation_keywords: ['trolley', 'choice', 'moral'],
          relationship_level: '>= 1',
          prerequisite_investigations: []
        },
        stages: []
      }
    ];

    it('should return empty array when no investigations available', () => {
      const result = engine.checkDiscoveryTriggers([], 'stoic_plains', []);
      expect(result).toEqual([]);
    });

    it('should filter by region when specified', () => {
      const result = engine.checkDiscoveryTriggers(availableInvestigations, 'stoic_plains', []);
      expect(result).toHaveLength(1);
      expect(result[0].investigation_id).toBe('ship_of_theseus');
    });

    it('should filter by observation keywords', () => {
      const result = engine.checkDiscoveryTriggers(
        availableInvestigations,
        undefined,
        ['trolley', 'moral', 'choice']
      );
      expect(result).toHaveLength(1);
      expect(result[0].investigation_id).toBe('trolley_problem');
    });

    it('should return investigations matching both region and observations', () => {
      const result = engine.checkDiscoveryTriggers(
        availableInvestigations,
        'stoic_plains',
        ['ship', 'identity']
      );
      expect(result).toHaveLength(1);
      expect(result[0].investigation_id).toBe('ship_of_theseus');
    });

    it('should return empty array when no matches', () => {
      const result = engine.checkDiscoveryTriggers(
        availableInvestigations,
        'nonexistent_region',
        ['unrelated', 'keywords']
      );
      expect(result).toEqual([]);
    });
  });

  describe('processInvestigationResponse', () => {
    const mockInvestigation: PhilosophicalInvestigation = {
      id: 'test-id',
      session_id: 'session-id',
      investigation_id: 'test_investigation',
      current_stage: 1,
      investigation_metadata: {
        title: 'Test Investigation',
        category: 'paradox',
        challenge_type: 'paradox'
      },
      discovered_at: '2024-01-01T00:00:00Z',
      completed_at: null,
      total_stages: 2,
      current_stage_data: {
        stage: 1,
        situation: 'Test situation',
        questions: ['Question 1'],
        mentor_perspectives: {}
      }
    };

    const mockStageData: InvestigationStage = {
      stage: 1,
      situation: 'Test situation',
      questions: ['Question 1'],
      mentor_perspectives: {},
      completes_investigation: false
    };

    it('should allow progression with valid response', () => {
      const result = engine.processInvestigationResponse(
        mockInvestigation,
        'This is my response',
        mockStageData
      );

      expect(result.canProgress).toBe(true);
      expect(result.nextStage).toBe(2);
      expect(result.isComplete).toBe(false);
    });

    it('should not allow progression with empty response', () => {
      const result = engine.processInvestigationResponse(
        mockInvestigation,
        '',
        mockStageData
      );

      expect(result.canProgress).toBe(false);
    });

    it('should mark as complete when stage completes investigation', () => {
      const completingStage: InvestigationStage = {
        ...mockStageData,
        completes_investigation: true
      };

      const result = engine.processInvestigationResponse(
        mockInvestigation,
        'Response',
        completingStage
      );

      expect(result.isComplete).toBe(true);
      expect(result.nextStage).toBeUndefined();
    });
  });

  describe('getMentorPerspective', () => {
    const stageData: InvestigationStage = {
      stage: 1,
      situation: 'Test',
      questions: [],
      mentor_perspectives: {
        marcus: 'Marcus perspective',
        sage: 'Sage perspective'
      }
    };

    it('should return mentor perspective when available', () => {
      const result = engine.getMentorPerspective(stageData, 'marcus');
      expect(result).toBe('Marcus perspective');
    });

    it('should return null for non-existent mentor', () => {
      const result = engine.getMentorPerspective(stageData, 'nonexistent');
      expect(result).toBeNull();
    });
  });

  describe('getAllMentorPerspectives', () => {
    const stageData: InvestigationStage = {
      stage: 1,
      situation: 'Test',
      questions: [],
      mentor_perspectives: {
        marcus: 'Marcus perspective',
        sage: 'Sage perspective'
      }
    };

    it('should return all mentor perspectives', () => {
      const result = engine.getAllMentorPerspectives(stageData);
      expect(result).toEqual({
        marcus: 'Marcus perspective',
        sage: 'Sage perspective'
      });
    });

    it('should return empty object when no perspectives', () => {
      const emptyStage: InvestigationStage = {
        stage: 1,
        situation: 'Test',
        questions: [],
        mentor_perspectives: {}
      };
      const result = engine.getAllMentorPerspectives(emptyStage);
      expect(result).toEqual({});
    });
  });

  describe('isInvestigationComplete', () => {
    it('should return true when investigation is completed', () => {
      const investigation: PhilosophicalInvestigation = {
        id: 'test-id',
        session_id: 'session-id',
        investigation_id: 'test',
        current_stage: 1,
        investigation_metadata: {},
        discovered_at: '2024-01-01T00:00:00Z',
        completed_at: '2024-01-02T00:00:00Z',
        total_stages: 1,
        current_stage_data: null
      };

      expect(engine.isInvestigationComplete(investigation)).toBe(true);
    });

    it('should return false when investigation is not completed', () => {
      const investigation: PhilosophicalInvestigation = {
        id: 'test-id',
        session_id: 'session-id',
        investigation_id: 'test',
        current_stage: 1,
        investigation_metadata: {},
        discovered_at: '2024-01-01T00:00:00Z',
        completed_at: null,
        total_stages: 2,
        current_stage_data: null
      };

      expect(engine.isInvestigationComplete(investigation)).toBe(false);
    });
  });

  describe('getCurrentStageData', () => {
    it('should return current stage data when available', () => {
      const stageData: InvestigationStage = {
        stage: 1,
        situation: 'Test',
        questions: [],
        mentor_perspectives: {}
      };

      const investigation: PhilosophicalInvestigation = {
        id: 'test-id',
        session_id: 'session-id',
        investigation_id: 'test',
        current_stage: 1,
        investigation_metadata: {},
        discovered_at: '2024-01-01T00:00:00Z',
        completed_at: null,
        total_stages: 2,
        current_stage_data: stageData
      };

      const result = engine.getCurrentStageData(investigation);
      expect(result).toEqual(stageData);
    });

    it('should return null when stage data is not available', () => {
      const investigation: PhilosophicalInvestigation = {
        id: 'test-id',
        session_id: 'session-id',
        investigation_id: 'test',
        current_stage: 1,
        investigation_metadata: {},
        discovered_at: '2024-01-01T00:00:00Z',
        completed_at: null,
        total_stages: 2,
        current_stage_data: null
      };

      const result = engine.getCurrentStageData(investigation);
      expect(result).toBeNull();
    });
  });

  describe('getProgressPercentage', () => {
    it('should calculate progress percentage correctly', () => {
      const investigation: PhilosophicalInvestigation = {
        id: 'test-id',
        session_id: 'session-id',
        investigation_id: 'test',
        current_stage: 2,
        investigation_metadata: {},
        discovered_at: '2024-01-01T00:00:00Z',
        completed_at: null,
        total_stages: 4,
        current_stage_data: null
      };

      const result = engine.getProgressPercentage(investigation);
      expect(result).toBe(50); // 2/4 * 100 = 50
    });

    it('should return 0 when total stages is 0', () => {
      const investigation: PhilosophicalInvestigation = {
        id: 'test-id',
        session_id: 'session-id',
        investigation_id: 'test',
        current_stage: 1,
        investigation_metadata: {},
        discovered_at: '2024-01-01T00:00:00Z',
        completed_at: null,
        total_stages: 0,
        current_stage_data: null
      };

      const result = engine.getProgressPercentage(investigation);
      expect(result).toBe(0);
    });

    it('should round progress percentage', () => {
      const investigation: PhilosophicalInvestigation = {
        id: 'test-id',
        session_id: 'session-id',
        investigation_id: 'test',
        current_stage: 1,
        investigation_metadata: {},
        discovered_at: '2024-01-01T00:00:00Z',
        completed_at: null,
        total_stages: 3,
        current_stage_data: null
      };

      const result = engine.getProgressPercentage(investigation);
      expect(result).toBe(33); // 1/3 * 100 = 33.33... rounded to 33
    });
  });
});

