import type { PatternAnalysis } from '@/types/insights';
import type { Choice } from '@/types/game';

export class PatternAnalyzer {
  analyzeChoicePatterns(choices: Choice[]): PatternAnalysis {
    const choiceTypes: Record<string, number> = {};
    
    choices.forEach(choice => {
      choiceTypes[choice.type] = (choiceTypes[choice.type] || 0) + 1;
    });

    return {
      id: `pattern_${Date.now()}`,
      pattern_type: 'choice',
      pattern_data: {
        distribution: choiceTypes,
        total: choices.length
      },
      visualization_data: {
        type: 'bar',
        labels: Object.keys(choiceTypes),
        data: Object.values(choiceTypes)
      },
      analyzed_at: new Date().toISOString()
    };
  }

  analyzePhilosophicalAlignment(
    choices: Choice[],
    relationships: Record<string, any>
  ): PatternAnalysis {
    const mentorCounts: Record<string, number> = {};
    
    choices.forEach(choice => {
      // Extract mentor from context
      const mentorMatch = choice.context.match(/(marcus|kenji|sage|lin)/i);
      if (mentorMatch) {
        const mentor = mentorMatch[0].toLowerCase();
        mentorCounts[mentor] = (mentorCounts[mentor] || 0) + 1;
      }
    });

    return {
      id: `pattern_${Date.now()}`,
      pattern_type: 'philosophical',
      pattern_data: {
        mentor_distribution: mentorCounts,
        alignment_scores: Object.fromEntries(
          Object.entries(mentorCounts).map(([mentor, count]) => [
            mentor,
            (count / choices.length) * 100
          ])
        )
      },
      visualization_data: {
        type: 'line',
        labels: choices.map(c => new Date(c.timestamp).toISOString().split('T')[0]),
        datasets: Object.keys(mentorCounts).map(mentor => ({
          label: mentor,
          data: choices.map(c => 
            c.context.toLowerCase().includes(mentor) ? 1 : 0
          )
        }))
      },
      analyzed_at: new Date().toISOString()
    };
  }
}

