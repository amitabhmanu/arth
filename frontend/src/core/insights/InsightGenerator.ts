import type { Insight, InsightType } from '@/types/insights';
import type { Choice } from '@/types/game';

export class InsightGenerator {
  generatePatternInsight(
    choices: Choice[],
    profile: Record<string, any>
  ): Insight | null {
    // Simple pattern detection - look for repeated choice contexts
    const contextCounts: Record<string, number> = {};
    
    choices.forEach(choice => {
      const key = choice.context || 'unknown';
      contextCounts[key] = (contextCounts[key] || 0) + 1;
    });

    // Find most common context
    const maxCount = Math.max(...Object.values(contextCounts));
    if (maxCount < 3) return null; // Not enough pattern

    const mostCommon = Object.entries(contextCounts)
      .find(([_, count]) => count === maxCount)?.[0];

    if (!mostCommon) return null;

    return {
      id: `insight_${Date.now()}`,
      insight_type: 'pattern',
      insight_text: `You consistently engage with ${mostCommon}`,
      supporting_data: { choice_count: maxCount, context: mostCommon },
      tags: ['pattern', mostCommon],
      confidence_score: Math.min(0.9, maxCount / 10),
      generated_at: new Date().toISOString(),
      viewed_at: null
    };
  }

  generateContradictionInsight(choices: Choice[]): Insight | null {
    // Simple contradiction detection - look for opposing choices
    // This is a simplified version - real implementation would use LLM
    if (choices.length < 2) return null;

    // Check for opposing contexts or choice texts
    const recentChoices = choices.slice(-5);
    const contexts = recentChoices.map(c => c.context);
    
    // Simple heuristic: if contexts vary significantly, might be contradiction
    const uniqueContexts = new Set(contexts);
    if (uniqueContexts.size < 2) return null;

    return {
      id: `insight_${Date.now()}`,
      insight_type: 'contradiction',
      insight_text: 'Your recent choices show different approaches',
      supporting_data: { examples: contexts },
      tags: ['contradiction'],
      confidence_score: 0.6,
      generated_at: new Date().toISOString(),
      viewed_at: null
    };
  }
}

