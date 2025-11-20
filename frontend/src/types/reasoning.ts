export interface PhilosophicalFramework {
  framework: string;
  confidence: number;
  indicators: string[];
}

export interface ReasoningQuality {
  score: number;
  strengths: string[];
  weaknesses: string[];
}

/**
 * Represents the analysis of a player's free-text reasoning input.
 * Identifies philosophical frameworks, strengths, weaknesses, and suggestions.
 */
export interface ReasoningAnalysis {
  philosophical_frameworks: PhilosophicalFramework[];
  reasoning_quality: ReasoningQuality;
  alignment_with_choice: number;
  contradictions: string[];
  suggestions: string;
}

