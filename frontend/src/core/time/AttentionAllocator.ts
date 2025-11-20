export interface ActivityCost {
  type: 'dialogue' | 'exploration' | 'travel' | 'reflection' | 'study' | 'meditation' | 'observation';
  cost: number;
}

export class AttentionAllocator {
  private static readonly DEFAULT_COSTS: Record<string, number> = {
    dialogue: 1,
    exploration: 1,
    travel: 1,
    reflection: 2,
    study: 2, // Reading philosophical texts - costs 1-2 points (using 2 as default)
    meditation: 1, // Practice mentor teachings - costs 1 point
    observation: 0 // Free contemplation - no cost
  };

  static getActivityCost(activityType: string): number {
    return this.DEFAULT_COSTS[activityType] || 1;
  }

  static validateActivity(availablePoints: number, cost: number): boolean {
    return availablePoints >= cost;
  }

  static calculateRemaining(used: number, total: number): number {
    return Math.max(0, total - used);
  }
}

