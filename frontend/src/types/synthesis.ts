export interface ConflictingPhilosophy {
  philosophy: string;
  mentor_id: string;
  position: string;
}

export interface PlayerResolution {
  choice: string;
  reasoning: string;
  synthesis_approach: string;
  synthesis_score?: number;
  evaluation?: string;
}

/**
 * Represents a synthesis crisis where conflicting philosophical perspectives create a dilemma.
 * Players must resolve these crises by synthesizing different viewpoints.
 */
export interface SynthesisCrisis {
  id: string;
  crisis_id: string;
  crisis_type: string;
  crisis_state: {
    situation: string;
  };
  conflicting_philosophies: ConflictingPhilosophy[];
  player_resolution: PlayerResolution | null;
  triggered_at: string;
  resolved_at: string | null;
}

export interface SynthesisStateData {
  activeCrises: SynthesisCrisis[];
  resolvedCrises: SynthesisCrisis[];
  synthesisScore: number; // 0-100
}

