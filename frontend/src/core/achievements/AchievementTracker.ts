import type { Achievement } from '@/types/achievements';
import { achievementsApi } from '@/services/api/achievements';

export class AchievementTracker {
  private achievements: Map<string, Achievement>;
  private sessionId: string | null;

  constructor(sessionId: string | null = null) {
    this.achievements = new Map();
    this.sessionId = sessionId;
  }

  setSessionId(sessionId: string): void {
    this.sessionId = sessionId;
  }

  async loadAchievements(): Promise<void> {
    if (!this.sessionId) {
      throw new Error('Session ID not set');
    }

    const achievements = await achievementsApi.getAchievements(this.sessionId);
    this.achievements.clear();
    achievements.forEach(ach => {
      this.achievements.set(ach.achievementType, ach);
    });
  }

  getAchievements(): Achievement[] {
    return Array.from(this.achievements.values());
  }

  hasAchievement(achievementType: string): boolean {
    return this.achievements.has(achievementType);
  }

  getAchievement(achievementType: string): Achievement | undefined {
    return this.achievements.get(achievementType);
  }

  async checkAndUnlock(): Promise<Achievement[]> {
    if (!this.sessionId) {
      throw new Error('Session ID not set');
    }

    const newlyUnlocked = await achievementsApi.checkAchievements(this.sessionId);
    newlyUnlocked.forEach(ach => {
      this.achievements.set(ach.achievementType, ach);
    });
    return newlyUnlocked;
  }

  async unlockAchievement(
    achievementType: string,
    metadata?: Record<string, any>
  ): Promise<Achievement> {
    if (!this.sessionId) {
      throw new Error('Session ID not set');
    }

    const achievement = await achievementsApi.unlockAchievement(this.sessionId, {
      achievement_type: achievementType,
      metadata
    });
    this.achievements.set(achievementType, achievement);
    return achievement;
  }

  getAchievementsByCategory(category: string): Achievement[] {
    return this.getAchievements().filter(ach => {
      // This would require loading achievement definitions
      // For now, return all achievements
      return true;
    });
  }
}

