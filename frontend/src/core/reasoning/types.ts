export type ReasoningAnalysisData = {
  philosophicalFrameworks: Array<{
    framework: string;
    confidence: number;
    indicators: string[];
  }>;
  reasoningQuality: {
    score: number;
    strengths: string[];
    weaknesses: string[];
  };
  alignmentWithChoice: number;
  contradictions: string[];
  suggestions: string;
};

