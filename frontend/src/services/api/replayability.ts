import { apiClient } from './client';

export interface ChallengeMode {
  name: string;
  description: string;
  attention_points_multiplier: number;
  hints_enabled?: boolean;
  achievement_bonus?: number;
  content_reduction?: number;
  discovery_bonus?: number;
  dialogue_depth_multiplier?: number;
}

export interface StartingPath {
  id: string;
  name: string;
  description: string;
  starting_region?: string;
  starting_mentor?: string;
  initial_bonuses?: Record<string, any>;
}

export interface NewGamePlusRequest {
  source_session_id: string;
  session_name?: string;
  challenge_mode?: string;
  selected_path?: string;
}

export interface ChallengeModeRequest {
  challenge_mode: string;
  session_name?: string;
  selected_path?: string;
}

export interface PathSelectionRequest {
  selected_path: string;
  session_name?: string;
}

export interface NewGamePlusResult {
  session_id: string;
  session_name: string;
  ng_plus_bonuses: Record<string, any>;
  message: string;
}

export const replayabilityApi = {
  getChallengeModes: async (): Promise<ChallengeMode[]> => {
    const response = await apiClient.instance.get<{ challenge_modes: ChallengeMode[] }>(
      '/replayability/challenge-modes'
    );
    return response.data.challenge_modes;
  },

  getStartingPaths: async (): Promise<StartingPath[]> => {
    const response = await apiClient.instance.get<{ starting_paths: StartingPath[] }>(
      '/replayability/starting-paths'
    );
    return response.data.starting_paths;
  },

  createNewGamePlus: async (request: NewGamePlusRequest): Promise<NewGamePlusResult> => {
    const response = await apiClient.instance.post<NewGamePlusResult>(
      '/replayability/new-game-plus',
      request
    );
    return response.data;
  },

  createChallengeModeSession: async (request: ChallengeModeRequest): Promise<NewGamePlusResult> => {
    const response = await apiClient.instance.post<NewGamePlusResult>(
      '/replayability/challenge-mode',
      request
    );
    return response.data;
  },

  createPathSelectedSession: async (request: PathSelectionRequest): Promise<NewGamePlusResult> => {
    const response = await apiClient.instance.post<NewGamePlusResult>(
      '/replayability/path-selection',
      request
    );
    return response.data;
  },
};

