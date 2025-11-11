import type { RelationshipData, RelationshipLevel } from './types';

export class RelationshipTracker {
  private relationships: Map<string, RelationshipData>;

  constructor(initialRelationships: RelationshipData[] = []) {
    this.relationships = new Map();
    initialRelationships.forEach(rel => {
      this.relationships.set(rel.mentorId, rel);
    });
  }

  getRelationship(mentorId: string): RelationshipData | null {
    return this.relationships.get(mentorId) || null;
  }

  getAllRelationships(): RelationshipData[] {
    return Array.from(this.relationships.values());
  }

  updateRelationship(
    mentorId: string,
    understandingDelta: number,
    trustDelta: number,
    impactDelta: number
  ): RelationshipData {
    const existing = this.relationships.get(mentorId);
    
    if (!existing) {
      const newRelationship = this.createDefault(mentorId);
      return this.updateRelationship(mentorId, understandingDelta, trustDelta, impactDelta);
    }

    const newUnderstanding = Math.max(0, Math.min(100, existing.understanding + understandingDelta));
    const newTrust = Math.max(0, Math.min(100, existing.trust + trustDelta));
    const newImpact = Math.max(0, Math.min(100, existing.impact + impactDelta));

    const newLevel = this.calculateLevel({
      understanding: newUnderstanding,
      trust: newTrust,
      impact: newImpact,
      level: existing.level
    });

    const levelChanged = newLevel !== existing.level;
    const progressionHistory = existing.progressionHistory || [];
    
    if (levelChanged) {
      progressionHistory.push({
        level: newLevel,
        timestamp: new Date().toISOString(),
        trigger: 'dialogue_exchange'
      });
    }

    const updated: RelationshipData = {
      mentorId,
      understanding: newUnderstanding,
      trust: newTrust,
      impact: newImpact,
      level: newLevel,
      lastUpdated: new Date().toISOString(),
      progressionHistory
    };

    this.relationships.set(mentorId, updated);
    return updated;
  }

  calculateLevel(relationship: { understanding: number; trust: number; impact: number }): RelationshipLevel {
    const average = (relationship.understanding + relationship.trust + relationship.impact) / 3;
    
    if (average >= 76) {
      return 4;
    } else if (average >= 51) {
      return 3;
    } else if (average >= 26) {
      return 2;
    } else {
      return 1;
    }
  }

  createDefault(mentorId: string): RelationshipData {
    const defaultRelationship: RelationshipData = {
      mentorId,
      understanding: 0,
      trust: 0,
      impact: 0,
      level: 1,
      lastUpdated: new Date().toISOString(),
      progressionHistory: [{
        level: 1,
        timestamp: new Date().toISOString(),
        trigger: 'initial_meeting'
      }]
    };

    this.relationships.set(mentorId, defaultRelationship);
    return defaultRelationship;
  }
}

