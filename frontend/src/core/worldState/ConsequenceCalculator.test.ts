import { describe, it, expect } from 'vitest';
import { ConsequenceCalculator } from './ConsequenceCalculator';
import type { ChoiceContext } from './ConsequenceCalculator';

describe('ConsequenceCalculator', () => {
  let calculator: ConsequenceCalculator;

  beforeEach(() => {
    calculator = new ConsequenceCalculator();
  });

  it('should calculate immediate consequence for help keywords', () => {
    const choice: ChoiceContext = {
      choiceId: 'choice_1',
      choiceText: 'I want to help the monks',
      regionId: 'mountain_monasteries'
    };

    const consequences = calculator.calculateConsequences(choice);

    expect(consequences.length).toBeGreaterThan(0);
    expect(consequences.some(c => c.type === 'immediate')).toBe(true);
  });

  it('should calculate short-term consequence for promise keywords', () => {
    const choice: ChoiceContext = {
      choiceId: 'choice_2',
      choiceText: 'I promise to return',
      regionId: 'coastal_cities'
    };

    const consequences = calculator.calculateConsequences(choice);

    expect(consequences.length).toBeGreaterThan(0);
    expect(consequences.some(c => c.type === 'short_term')).toBe(true);
  });

  it('should calculate long-term consequence for transformation keywords', () => {
    const choice: ChoiceContext = {
      choiceId: 'choice_3',
      choiceText: 'I want to transform everything',
      regionId: 'open_grasslands'
    };

    const consequences = calculator.calculateConsequences(choice);

    expect(consequences.length).toBeGreaterThan(0);
    expect(consequences.some(c => c.type === 'long_term')).toBe(true);
  });

  it('should calculate ripple effect for universal keywords', () => {
    const choice: ChoiceContext = {
      choiceId: 'choice_4',
      choiceText: 'This affects all regions',
      regionId: 'mountain_monasteries'
    };

    const consequences = calculator.calculateConsequences(choice);

    expect(consequences.length).toBeGreaterThan(0);
    expect(consequences.some(c => c.type === 'ripple')).toBe(true);
    const ripple = consequences.find(c => c.type === 'ripple');
    expect(ripple?.effects.length).toBeGreaterThan(1);
  });

  it('should determine consequence type', () => {
    const choice: ChoiceContext = {
      choiceId: 'choice_5',
      choiceText: 'I want to help',
      regionId: 'mountain_monasteries'
    };

    const type = calculator.determineConsequenceType(choice);
    expect(['immediate', 'short_term', 'long_term', 'ripple']).toContain(type);
  });
});

