export type RelationshipLevel = 1 | 2 | 3 | 4;

export interface RelationshipData {
  mentorId: string;
  understanding: number;
  trust: number;
  impact: number;
  level: RelationshipLevel;
  lastUpdated?: string;
  progressionHistory?: Array<{
    level: RelationshipLevel;
    timestamp: string;
    trigger: string;
  }>;
}
