import type { TimeAllocationData, Activity } from '../../types/time';

export class TimeManager {
  private allocation: TimeAllocationData;

  constructor(initialAllocation?: TimeAllocationData) {
    this.allocation = initialAllocation || {
      currentDate: new Date().toISOString().split('T')[0],
      totalAttentionPoints: 7, // Increased from 5
      usedAttentionPoints: 0,
      activities: [],
      lastReset: new Date().toISOString()
    };
  }

  getAllocation(): TimeAllocationData {
    return { ...this.allocation };
  }

  getRemainingPoints(): number {
    return this.allocation.totalAttentionPoints - this.allocation.usedAttentionPoints;
  }

  canPerformActivity(cost: number): boolean {
    return this.getRemainingPoints() >= cost;
  }

  allocateActivity(activity: Omit<Activity, 'id' | 'timestamp'>): boolean {
    if (!this.canPerformActivity(activity.cost)) {
      return false;
    }

    const newActivity: Activity = {
      id: `act_${this.allocation.activities.length + 1}`,
      ...activity,
      timestamp: new Date().toISOString()
    };

    this.allocation = {
      ...this.allocation,
      usedAttentionPoints: this.allocation.usedAttentionPoints + activity.cost,
      activities: [...this.allocation.activities, newActivity]
    };

    return true;
  }

  resetDay(): void {
    this.allocation = {
      currentDate: new Date().toISOString().split('T')[0],
      totalAttentionPoints: 7, // Increased from 5
      usedAttentionPoints: 0,
      activities: [],
      lastReset: new Date().toISOString()
    };
  }

  updateAllocation(updates: Partial<TimeAllocationData>): void {
    this.allocation = {
      ...this.allocation,
      ...updates
    };
  }
}

