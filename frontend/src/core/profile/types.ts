export type AlignmentScores = {
  stoicism?: number;
  buddhism?: number;
  existentialism?: number;
  confucianism?: number;
  [key: string]: number | undefined;
};

export interface ChoicePattern {
  pattern: string;
  frequency: number;
  traditions: string[];
}

export interface DominantTradition {
  tradition: string;
  score: number;
}

export interface PhilosophicalProfileData {
  alignmentScores: AlignmentScores;
  choicePatterns: ChoicePattern[];
  dominantTraditions: DominantTradition[];
  lastUpdated?: string;
}

