export type InsightType = 'pattern' | 'contradiction' | 'growth' | 'alignment';

/**
 * Represents an AI-generated insight about the player's journey.
 * Insights can identify patterns, contradictions, growth, or alignment shifts.
 */
export interface Insight {
  id: string;
  insight_type: InsightType;
  insight_text: string;
  supporting_data: Record<string, any>;
  tags: string[];
  confidence_score: number | null;
  generated_at: string;
  viewed_at: string | null;
}

export interface PatternAnalysis {
  id: string;
  pattern_type: 'choice' | 'philosophical' | 'relationship' | 'temporal';
  pattern_data: Record<string, any>;
  visualization_data: Record<string, any>;
  analyzed_at: string;
  updated_at?: string;
}

export interface InsightStateData {
  insights: Insight[];
  lastGenerated: string | null;
  unviewedCount: number;
}

