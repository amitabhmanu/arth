import { apiClient } from './client';
const client = apiClient.instance;
import type { PhilosophicalProfileData, AlignmentScores, ChoicePattern, DominantTradition } from '../../core/profile/types';

export interface ProfileResponse {
  id: string;
  session_id: string;
  alignment_scores: AlignmentScores;
  choice_patterns: ChoicePattern[];
  dominant_traditions: DominantTradition[];
  created_at: string;
  updated_at?: string;
}

export interface AnalyzeChoiceRequest {
  choice_id?: string;
  choice_text: string;
  choice_type: 'guided' | 'free_text';
  context: string;
  mentor_id: string;
}

export interface AnalyzeChoiceResponse {
  impact: {
    alignment_changes: AlignmentScores;
    pattern_detected: string | null;
  };
  updated_profile: {
    alignment_scores: AlignmentScores;
    choice_patterns: ChoicePattern[];
    dominant_traditions: DominantTradition[];
  };
}

export async function getProfile(sessionId: string): Promise<PhilosophicalProfileData | null> {
  try {
    const response = await client.get<ProfileResponse>(`/profile/${sessionId}`);
    
    const profile = response.data;
    return {
      alignmentScores: profile.alignment_scores,
      choicePatterns: profile.choice_patterns,
      dominantTraditions: profile.dominant_traditions,
      lastUpdated: profile.updated_at || profile.created_at
    };
  } catch (error: any) {
    if (error.response?.status === 404) {
      return null;
    }
    throw error;
  }
}

export async function analyzeChoice(
  sessionId: string,
  choiceData: AnalyzeChoiceRequest
): Promise<AnalyzeChoiceResponse> {
  const response = await client.post<AnalyzeChoiceResponse>(
    `/profile/${sessionId}/analyze-choice`,
    choiceData
  );
  
  return response.data;
}

