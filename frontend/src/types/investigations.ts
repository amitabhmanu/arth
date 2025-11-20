export interface InvestigationStage {
  stage: number;
  situation: string;
  questions: string[];
  mentor_perspectives: Record<string, string>;
  unlocks_next?: string;
  completes_investigation?: boolean;
}

export interface InvestigationDefinition {
  investigation_id: string;
  title: string;
  category: string;
  challenge_type: 'paradox' | 'ethical_dilemma' | 'thought_experiment' | 'philosophical_question';
  description: string;
  discovery_trigger: {
    region?: string;
    observation_keywords?: string[];
    relationship_level?: string;
    prerequisite_investigations?: string[];
  };
  stages: InvestigationStage[];
  reflection_prompts: string[];
  synthesis_connections?: string[];
  philosophical_impact?: Record<string, number>;
}

export interface InvestigationProgress {
  id: string;
  investigation_id: string;
  stage_number: number;
  player_responses: any[];
  mentor_perspectives_viewed: string[];
  stage_metadata: Record<string, any>;
  completed_at: string | null;
  created_at: string;
}

export interface PhilosophicalInvestigation {
  id: string;
  investigation_id: string;
  title: string;
  category: string;
  challenge_type: string;
  description: string;
  current_stage: number;
  current_stage_data?: InvestigationStage;
  discovered_at: string | null;
  completed_at: string | null;
  player_insights: Record<string, any>;
  total_stages: number;
}

export interface InvestigationStateData {
  discovered: PhilosophicalInvestigation[];
  available: InvestigationDefinition[];
  active: PhilosophicalInvestigation | null;
}

