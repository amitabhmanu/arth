import type { PhilosophicalProfileData, AlignmentScores, ChoicePattern, DominantTradition } from './types';

export class PhilosophicalProfile {
  private profile: PhilosophicalProfileData;

  constructor(initialProfile?: PhilosophicalProfileData) {
    this.profile = initialProfile || {
      alignmentScores: {},
      choicePatterns: [],
      dominantTraditions: []
    };
  }

  getProfile(): PhilosophicalProfileData {
    return {
      ...this.profile,
      alignmentScores: { ...this.profile.alignmentScores },
      choicePatterns: this.profile.choicePatterns.map(p => ({ ...p })),
      dominantTraditions: this.profile.dominantTraditions.map(t => ({ ...t }))
    };
  }

  updateAlignment(tradition: string, delta: number): void {
    const current = this.profile.alignmentScores[tradition] || 0;
    this.profile.alignmentScores[tradition] = Math.max(0, Math.min(100, current + delta));
    this.updateDominantTraditions();
    this.profile.lastUpdated = new Date().toISOString();
  }

  addChoicePattern(pattern: string, traditions: string[]): void {
    const existing = this.profile.choicePatterns.find(p => p.pattern === pattern);
    
    if (existing) {
      existing.frequency += 1;
    } else {
      this.profile.choicePatterns.push({
        pattern,
        frequency: 1,
        traditions
      });
    }
    
    this.profile.lastUpdated = new Date().toISOString();
  }

  updateDominantTraditions(): void {
    const scores = this.profile.alignmentScores;
    const sorted = Object.entries(scores)
      .sort(([, a], [, b]) => (b || 0) - (a || 0))
      .slice(0, 3)
      .map(([tradition, score]) => ({
        tradition,
        score: score || 0
      })) as DominantTradition[];

    this.profile.dominantTraditions = sorted;
  }
}

