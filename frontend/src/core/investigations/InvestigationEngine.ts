import type { InvestigationDefinition, PhilosophicalInvestigation, InvestigationStage } from '@/types/investigations';

export class InvestigationEngine {
  /**
   * Check if investigations can be discovered based on current context
   */
  checkDiscoveryTriggers(
    available: InvestigationDefinition[],
    region?: string,
    observations?: string[]
  ): InvestigationDefinition[] {
    if (!available || available.length === 0) {
      return [];
    }

    // Filter by region if specified
    let filtered = available;
    if (region) {
      filtered = filtered.filter((inv) => {
        const trigger = inv.discovery_trigger;
        // If no trigger or no region specified in trigger, include it (assuming it matches region)
        if (!trigger || !trigger.region) {
          return true;
        }
        return trigger.region === region;
      });
    }

    // Filter by observation keywords if specified
    // Observation keywords are a hint/bonus - if they match, great, but they shouldn't
    // prevent investigations from showing if the region matches
    // This allows investigations to be discovered even if the auto-generated observations
    // from region descriptions don't perfectly match the investigation keywords
    // The backend already does its own filtering, so this is just for additional frontend filtering
    // if needed. For now, we'll be lenient and show investigations that match the region
    // regardless of observation keywords, since the backend handles the main filtering.

    return filtered;
  }

  /**
   * Process investigation response and determine next action
   */
  processInvestigationResponse(
    investigation: PhilosophicalInvestigation,
    playerResponse: string,
    stageData: InvestigationStage
  ): {
    canProgress: boolean;
    nextStage?: number;
    isComplete: boolean;
  } {
    const canProgress = !!playerResponse && playerResponse.trim().length > 0;
    const isComplete = stageData.completes_investigation === true;
    const nextStage = isComplete ? undefined : investigation.current_stage + 1;

    return {
      canProgress,
      nextStage,
      isComplete,
    };
  }

  /**
   * Get mentor perspective for a specific mentor
   */
  getMentorPerspective(
    stageData: InvestigationStage,
    mentorId: string
  ): string | null {
    return stageData.mentor_perspectives[mentorId] || null;
  }

  /**
   * Get all mentor perspectives for a stage
   */
  getAllMentorPerspectives(stageData: InvestigationStage): Record<string, string> {
    return stageData.mentor_perspectives || {};
  }

  /**
   * Check if investigation is complete
   */
  isInvestigationComplete(investigation: PhilosophicalInvestigation): boolean {
    return investigation.completed_at !== null;
  }

  /**
   * Get current stage data
   */
  getCurrentStageData(investigation: PhilosophicalInvestigation): InvestigationStage | null {
    return investigation.current_stage_data || null;
  }

  /**
   * Calculate investigation progress percentage
   */
  getProgressPercentage(investigation: PhilosophicalInvestigation): number {
    if (investigation.total_stages === 0) {
      return 0;
    }
    return Math.round((investigation.current_stage / investigation.total_stages) * 100);
  }
}

