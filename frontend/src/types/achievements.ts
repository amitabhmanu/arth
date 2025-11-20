export interface Achievement {
  id: string;
  sessionId: string;
  achievementType: string;
  unlockedAt: string; // ISO timestamp
  metadata: Record<string, any>;
}

export interface AchievementDefinition {
  name: string;
  description: string;
  bonusPoints: number;
  category: string;
}

export interface AchievementCategory {
  name: string;
  description: string;
}

