export interface Mentor {
  id: string;
  name: string;
  philosophy: string;
  title: string;
  description: string;
  available?: boolean;
}

export interface MentorDetail extends Mentor {
  traits: string[];
  core_beliefs: string[];
  speech_patterns: {
    vocabulary: string[];
    tone: string;
    question_style: string;
    sentence_length: string;
    formality: string;
  };
  personality?: {
    openness: number;
    conscientiousness: number;
    extraversion: number;
    agreeableness: number;
    neuroticism: number;
  };
}

