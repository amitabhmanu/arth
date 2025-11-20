import type { SynthesisCrisis, ConflictingPhilosophy } from '@/types/synthesis';

export class SynthesisEngine {
  checkCrisisTrigger(
    relationships: Record<string, any>,
    profile: Record<string, any>,
    choices: any[]
  ): SynthesisCrisis | null {
    // Check if we have at least 2 relationships at level 3+
    const highLevelRelationships = Object.entries(relationships)
      .filter(([_, rel]: [string, any]) => rel.level >= 3);

    if (highLevelRelationships.length < 2) {
      return null;
    }

    // Check for conflicting philosophies
    const philosophies = new Set<string>();
    highLevelRelationships.forEach(([mentorId, _]: [string, any]) => {
      const philosophy = this.getMentorPhilosophy(mentorId);
      if (philosophy) {
        philosophies.add(philosophy);
      }
    });

    if (philosophies.size < 2) {
      return null;
    }

    // Generate crisis
    const conflictingPhilosophies: ConflictingPhilosophy[] = [];
    highLevelRelationships.forEach(([mentorId, _]: [string, any]) => {
      const philosophy = this.getMentorPhilosophy(mentorId);
      if (philosophy) {
        conflictingPhilosophies.push({
          philosophy,
          mentor_id: mentorId,
          position: this.getPhilosophyPosition(philosophy)
        });
      }
    });

    return {
      id: `crisis_${Date.now()}`,
      crisis_id: 'conflicting_duties',
      crisis_type: 'duty_conflict',
      crisis_state: {
        situation: 'A village needs immediate help, but you\'ve made a promise to meet a mentor at a specific time.'
      },
      conflicting_philosophies: conflictingPhilosophies,
      player_resolution: null,
      triggered_at: new Date().toISOString(),
      resolved_at: null
    };
  }

  resolveCrisis(
    crisis: SynthesisCrisis,
    resolution: {
      choice: string;
      reasoning: string;
      synthesisApproach: string;
    }
  ): number {
    // Calculate synthesis score (simplified)
    // Real implementation would use LLM on backend
    let score = 50; // Base score

    // Bonus for integrative approach
    if (resolution.synthesisApproach === 'integrative') {
      score += 20;
    }

    // Bonus for detailed reasoning
    if (resolution.reasoning.length > 100) {
      score += 15;
    }

    // Bonus for addressing both philosophies
    const mentionsBoth = crisis.conflicting_philosophies.every(cp =>
      resolution.reasoning.toLowerCase().includes(cp.philosophy.toLowerCase())
    );
    if (mentionsBoth) {
      score += 15;
    }

    return Math.min(100, score);
  }

  private getMentorPhilosophy(mentorId: string): string | null {
    const map: Record<string, string> = {
      'marcus': 'stoicism',
      'kenji': 'buddhism',
      'sage': 'existentialism',
      'lin': 'confucianism'
    };
    return map[mentorId.toLowerCase()] || null;
  }

  private getPhilosophyPosition(philosophy: string): string {
    const positions: Record<string, string> = {
      'stoicism': 'Maintain your commitments and act with virtue',
      'buddhism': 'Help others without attachment to outcomes',
      'existentialism': 'Create your own meaning through authentic choice',
      'confucianism': 'Honor your duties to community and relationships'
    };
    return positions[philosophy] || 'Consider all perspectives';
  }
}

