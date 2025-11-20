export interface Activity {
  id: string;
  type: 'dialogue' | 'exploration' | 'travel' | 'reflection' | 'study' | 'meditation' | 'observation';
  cost: number;
  regionId?: string;
  mentorId?: string;
  locationId?: string;
  timestamp: string;
}

export interface TimeAllocationData {
  currentDate: string; // ISO date
  totalAttentionPoints: number; // Default: 7 (increased from 5)
  usedAttentionPoints: number;
  activities: Activity[];
  lastReset: string; // ISO timestamp when attention points were last reset
}

export interface AttentionProgressionData {
  basePoints: number; // Base attention points (default: 7)
  bonusPoints: number; // Bonus from achievements
  totalPoints: number; // Base + bonus
  progressionLevel: number;
  unlockedAchievements: string[];
}

