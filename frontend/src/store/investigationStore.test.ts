import { describe, it, expect, beforeEach, vi } from 'vitest';
import { useInvestigationStore } from './investigationStore';
import type { PhilosophicalInvestigation, InvestigationDefinition } from '@/types/investigations';

// Mock the API - the store uses `import * as investigationsApi`
// Use vi.hoisted to define mocks before the mock factory
const { 
  mockGetAvailable, 
  mockGetDiscovered, 
  mockDiscover, 
  mockGetInvestigation,
  mockProgressInvestigation,
  mockGetMentorPerspectives 
} = vi.hoisted(() => {
  return {
    mockGetAvailable: vi.fn(),
    mockGetDiscovered: vi.fn(),
    mockDiscover: vi.fn(),
    mockGetInvestigation: vi.fn(),
    mockProgressInvestigation: vi.fn(),
    mockGetMentorPerspectives: vi.fn()
  };
});

vi.mock('@/services/api/investigations', () => ({
  investigationsApi: {
    getAvailable: mockGetAvailable,
    getDiscovered: mockGetDiscovered,
    discover: mockDiscover,
    getInvestigation: mockGetInvestigation,
    progressInvestigation: mockProgressInvestigation,
    getMentorPerspectives: mockGetMentorPerspectives
  }
}));

vi.mock('@/store/toastStore', () => ({
  useToastStore: {
    getState: () => ({
      showToast: vi.fn()
    })
  }
}));

describe('InvestigationStore', () => {
  beforeEach(() => {
    // Reset store state
    useInvestigationStore.getState().reset();
    // Clear all mocks
    mockGetAvailable.mockClear();
    mockGetDiscovered.mockClear();
    mockDiscover.mockClear();
    mockGetInvestigation.mockClear();
    mockProgressInvestigation.mockClear();
    mockGetMentorPerspectives.mockClear();
  });

  describe('loadAvailable', () => {
    it('should load available investigations', async () => {
      const mockAvailable: InvestigationDefinition[] = [
        {
          investigation_id: 'ship_of_theseus',
          title: 'The Ship of Theseus',
          category: 'paradox',
          challenge_type: 'paradox',
          description: 'A classic paradox',
          discovery_trigger: {
            region: null,
            observation_keywords: [],
            relationship_level: '>= 1',
            prerequisite_investigations: []
          },
          stages: []
        }
      ];

      // Set up mock before calling
      mockGetAvailable.mockResolvedValueOnce(mockAvailable);

      await useInvestigationStore.getState().loadAvailable('session-id', 'region-id', ['observation']);

      const state = useInvestigationStore.getState().state;
      expect(state.available).toEqual(mockAvailable);
      expect(useInvestigationStore.getState().isLoading).toBe(false);
      expect(useInvestigationStore.getState().error).toBeNull();
      expect(mockGetAvailable).toHaveBeenCalledWith('session-id', 'region-id', ['observation']);
    });

    it('should handle errors when loading available investigations', async () => {
      const error = new Error('Failed to load');
      mockGetAvailable.mockRejectedValueOnce(error);

      await useInvestigationStore.getState().loadAvailable('session-id');

      expect(useInvestigationStore.getState().isLoading).toBe(false);
      expect(useInvestigationStore.getState().error).toContain('Failed');
    });
  });

  describe('loadDiscovered', () => {
    it('should load discovered investigations', async () => {
      const mockDiscovered: PhilosophicalInvestigation[] = [
        {
          id: 'inv-1',
          session_id: 'session-id',
          investigation_id: 'ship_of_theseus',
          current_stage: 1,
          investigation_metadata: {
            title: 'The Ship of Theseus',
            category: 'paradox',
            challenge_type: 'paradox'
          },
          discovered_at: '2024-01-01T00:00:00Z',
          completed_at: null,
          total_stages: 2,
          current_stage_data: null
        }
      ];

      mockGetDiscovered.mockResolvedValueOnce(mockDiscovered);

      await useInvestigationStore.getState().loadDiscovered('session-id', false);

      const state = useInvestigationStore.getState().state;
      expect(state.discovered).toEqual(mockDiscovered);
      expect(useInvestigationStore.getState().isLoading).toBe(false);
      expect(mockGetDiscovered).toHaveBeenCalledWith('session-id', false);
    });

    it('should handle errors when loading discovered investigations', async () => {
      const error = new Error('Failed to load');
      mockGetDiscovered.mockRejectedValueOnce(error);

      await useInvestigationStore.getState().loadDiscovered('session-id');

      expect(useInvestigationStore.getState().isLoading).toBe(false);
      expect(useInvestigationStore.getState().error).toContain('Failed');
    });
  });

  describe('discoverInvestigation', () => {
    it('should discover an investigation', async () => {
      const mockInvestigation: PhilosophicalInvestigation = {
        id: 'inv-1',
        session_id: 'session-id',
        investigation_id: 'ship_of_theseus',
        current_stage: 1,
        investigation_metadata: {
          title: 'The Ship of Theseus',
          category: 'paradox',
          challenge_type: 'paradox'
        },
        discovered_at: '2024-01-01T00:00:00Z',
        completed_at: null,
        total_stages: 2,
        current_stage_data: null
      };

      mockDiscover.mockResolvedValueOnce(mockInvestigation);

      const result = await useInvestigationStore.getState().discoverInvestigation(
        'session-id',
        'ship_of_theseus'
      );

      expect(result).toEqual(mockInvestigation);
      const state = useInvestigationStore.getState().state;
      expect(state.discovered).toContainEqual(mockInvestigation);
      expect(mockDiscover).toHaveBeenCalledWith('session-id', { investigation_id: 'ship_of_theseus' });
    });

    it('should handle errors when discovering investigation', async () => {
      const error = new Error('Failed to discover');
      mockDiscover.mockRejectedValueOnce(error);

      const result = await useInvestigationStore.getState().discoverInvestigation(
        'session-id',
        'ship_of_theseus'
      );

      expect(result).toBeNull();
      expect(useInvestigationStore.getState().error).toContain('Failed');
    });
  });

  describe('progressInvestigation', () => {
    it('should progress an investigation', async () => {
      const initialInvestigation: PhilosophicalInvestigation = {
        id: 'inv-1',
        session_id: 'session-id',
        investigation_id: 'ship_of_theseus',
        current_stage: 1,
        investigation_metadata: {
          title: 'The Ship of Theseus',
          category: 'paradox',
          challenge_type: 'paradox'
        },
        discovered_at: '2024-01-01T00:00:00Z',
        completed_at: null,
        total_stages: 2,
        current_stage_data: null
      };

      const updatedInvestigation: PhilosophicalInvestigation = {
        ...initialInvestigation,
        current_stage: 2
      };

      // Set initial state by discovering the investigation first
      mockGetDiscovered.mockResolvedValueOnce([initialInvestigation]);
      await useInvestigationStore.getState().loadDiscovered('session-id');

      mockProgressInvestigation.mockResolvedValueOnce(updatedInvestigation);

      const result = await useInvestigationStore.getState().progressInvestigation(
        'session-id',
        'ship_of_theseus',
        1,
        'My response',
        ['marcus']
      );

      expect(result).toEqual(updatedInvestigation);
      const state = useInvestigationStore.getState().state;
      const updated = state.discovered.find(inv => inv.investigation_id === 'ship_of_theseus');
      expect(updated?.current_stage).toBe(2);
      expect(mockProgressInvestigation).toHaveBeenCalledWith(
        'session-id',
        'ship_of_theseus',
        {
          stage: 1,
          player_response: 'My response',
          mentor_perspectives_viewed: ['marcus']
        }
      );
    });
  });

  describe('setActiveInvestigation', () => {
    it('should set active investigation', () => {
      const investigation: PhilosophicalInvestigation = {
        id: 'inv-1',
        session_id: 'session-id',
        investigation_id: 'ship_of_theseus',
        current_stage: 1,
        investigation_metadata: {
          title: 'The Ship of Theseus',
          category: 'paradox',
          challenge_type: 'paradox'
        },
        discovered_at: '2024-01-01T00:00:00Z',
        completed_at: null,
        total_stages: 2,
        current_stage_data: null
      };

      useInvestigationStore.getState().setActiveInvestigation(investigation);

      expect(useInvestigationStore.getState().state.active).toEqual(investigation);
    });

    it('should clear active investigation when set to null', () => {
      const investigation: PhilosophicalInvestigation = {
        id: 'inv-1',
        session_id: 'session-id',
        investigation_id: 'ship_of_theseus',
        current_stage: 1,
        investigation_metadata: {},
        discovered_at: '2024-01-01T00:00:00Z',
        completed_at: null,
        total_stages: 2,
        current_stage_data: null
      };

      useInvestigationStore.getState().setActiveInvestigation(investigation);
      expect(useInvestigationStore.getState().state.active).toEqual(investigation);

      useInvestigationStore.getState().setActiveInvestigation(null);
      expect(useInvestigationStore.getState().state.active).toBeNull();
    });
  });

  describe('reset', () => {
    it('should reset store to initial state', async () => {
      // Set some state by loading data
      const mockAvailable: InvestigationDefinition[] = [];
      mockGetAvailable.mockResolvedValueOnce(mockAvailable);
      await useInvestigationStore.getState().loadAvailable('session-id');

      useInvestigationStore.getState().reset();

      const state = useInvestigationStore.getState();
      expect(state.state.discovered).toEqual([]);
      expect(state.state.available).toEqual([]);
      expect(state.state.active).toBeNull();
      expect(state.isLoading).toBe(false);
      expect(state.error).toBeNull();
    });
  });
});

