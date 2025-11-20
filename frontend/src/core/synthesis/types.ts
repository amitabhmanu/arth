export type SynthesisCrisisData = {
  id: string;
  crisisId: string;
  crisisType: string;
  crisisState: Record<string, any>;
  conflictingPhilosophies: Array<{
    philosophy: string;
    mentorId: string;
    position: string;
  }>;
  playerResolution: {
    choice: string;
    reasoning: string;
    synthesisApproach: string;
  } | null;
  triggeredAt: string;
  resolvedAt: string | null;
};

export type SynthesisStateData = {
  activeCrises: SynthesisCrisisData[];
  resolvedCrises: SynthesisCrisisData[];
  synthesisScore: number;
};

