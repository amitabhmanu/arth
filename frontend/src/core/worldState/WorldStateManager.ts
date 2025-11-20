import type { WorldStateData, Consequence } from '../../types/worldState';

export class WorldStateManager {
  private worldState: WorldStateData;

  constructor(initialState?: WorldStateData) {
    this.worldState = initialState || {
      globalState: {},
      consequenceQueue: [],
      lastUpdated: new Date().toISOString()
    };
  }

  getWorldState(): WorldStateData {
    return { ...this.worldState };
  }

  applyConsequence(consequence: Consequence): void {
    if (consequence.type === 'immediate') {
      this._applyEffects(consequence);
    } else {
      // Queue delayed consequences
      const queue = [...this.worldState.consequenceQueue];
      queue.push(consequence);
      this.worldState.consequenceQueue = queue;
    }
    this.worldState.lastUpdated = new Date().toISOString();
  }

  processConsequenceQueue(): void {
    const currentTime = new Date();
    const readyConsequences: Consequence[] = [];
    const remainingQueue: Consequence[] = [];

    for (const cons of this.worldState.consequenceQueue) {
      if (cons.scheduledFor) {
        const scheduledTime = new Date(cons.scheduledFor);
        if (scheduledTime <= currentTime) {
          readyConsequences.push(cons);
        } else {
          remainingQueue.push(cons);
        }
      } else {
        // No scheduled time means it's ready
        readyConsequences.push(cons);
      }
    }

    // Apply ready consequences
    for (const cons of readyConsequences) {
      this._applyEffects(cons);
    }

    this.worldState.consequenceQueue = remainingQueue;
    this.worldState.lastUpdated = new Date().toISOString();
  }

  private _applyEffects(consequence: Consequence): void {
    for (const effect of consequence.effects) {
      const regionId = effect.regionId;
      if (!regionId) continue;

      if (!this.worldState.globalState[regionId]) {
        this.worldState.globalState[regionId] = {};
      }

      this.worldState.globalState[regionId] = {
        ...this.worldState.globalState[regionId],
        ...effect.changes
      };
    }
  }

  updateWorldState(updates: Partial<WorldStateData>): void {
    this.worldState = {
      ...this.worldState,
      ...updates,
      lastUpdated: new Date().toISOString()
    };
  }
}

