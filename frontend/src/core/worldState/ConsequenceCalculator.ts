import type { Consequence } from '../../types/worldState';

export interface ChoiceContext {
  choiceId: string;
  choiceText: string;
  regionId?: string;
  locationId?: string;
  mentorId?: string;
}

export class ConsequenceCalculator {
  calculateConsequences(choice: ChoiceContext): Consequence[] {
    const consequences: Consequence[] = [];

    // Example: Immediate consequence for helping
    if (this.containsKeywords(choice.choiceText, ['help', 'assist', 'aid'])) {
      consequences.push({
        id: `cons_${choice.choiceId}_immediate`,
        type: 'immediate',
        trigger: 'player_choice',
        effects: [{
          regionId: choice.regionId || 'unknown',
          locationId: choice.locationId,
          changes: {
            help_given: true,
            help_count: 1
          }
        }]
      });
    }

    // Example: Short-term consequence for promises
    if (this.containsKeywords(choice.choiceText, ['promise', 'commit', 'pledge'])) {
      const scheduledTime = new Date();
      scheduledTime.setDate(scheduledTime.getDate() + 1);
      
      consequences.push({
        id: `cons_${choice.choiceId}_short_term`,
        type: 'short_term',
        trigger: 'player_choice',
        effects: [{
          regionId: choice.regionId || 'unknown',
          locationId: choice.locationId,
          changes: {
            promise_made: true,
            promise_fulfilled: false
          }
        }],
        scheduledFor: scheduledTime.toISOString()
      });
    }

    // Example: Long-term consequence for significant choices
    if (this.containsKeywords(choice.choiceText, ['transform', 'change everything', 'revolution'])) {
      const scheduledTime = new Date();
      scheduledTime.setDate(scheduledTime.getDate() + 7);
      
      consequences.push({
        id: `cons_${choice.choiceId}_long_term`,
        type: 'long_term',
        trigger: 'player_choice',
        effects: [{
          regionId: choice.regionId || 'unknown',
          locationId: choice.locationId,
          changes: {
            transformation_begun: true
          }
        }],
        scheduledFor: scheduledTime.toISOString()
      });
    }

    // Example: Ripple effect for choices affecting multiple regions
    if (this.containsKeywords(choice.choiceText, ['all regions', 'everywhere', 'all places'])) {
      consequences.push({
        id: `cons_${choice.choiceId}_ripple`,
        type: 'ripple',
        trigger: 'player_choice',
        effects: [
          {
            regionId: 'mountain_monasteries',
            changes: { ripple_effect: true }
          },
          {
            regionId: 'coastal_cities',
            changes: { ripple_effect: true }
          },
          {
            regionId: 'open_grasslands',
            changes: { ripple_effect: true }
          }
        ]
      });
    }

    return consequences;
  }

  determineConsequenceType(choice: ChoiceContext): 'immediate' | 'short_term' | 'long_term' | 'ripple' {
    const consequences = this.calculateConsequences(choice);
    if (consequences.length === 0) {
      return 'immediate'; // Default
    }
    return consequences[0].type;
  }

  private containsKeywords(text: string, keywords: string[]): boolean {
    const lowerText = text.toLowerCase();
    return keywords.some(keyword => lowerText.includes(keyword.toLowerCase()));
  }
}

