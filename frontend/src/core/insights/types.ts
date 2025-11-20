export type InsightData = {
  id: string;
  insightType: 'pattern' | 'contradiction' | 'growth' | 'alignment';
  insightText: string;
  supportingData: Record<string, any>;
  tags: string[];
  confidenceScore: number | null;
  generatedAt: string;
  viewedAt: string | null;
};

export type PatternAnalysisData = {
  id: string;
  patternType: 'choice' | 'philosophical' | 'relationship' | 'temporal';
  patternData: Record<string, any>;
  visualizationData: Record<string, any>;
  analyzedAt: string;
};

