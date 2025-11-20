import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { PhilosophicalProfileView } from './PhilosophicalProfileView';
import type { PhilosophicalProfileData } from '@/types/profile';

describe('PhilosophicalProfileView', () => {
  const mockProfile: PhilosophicalProfileData = {
    alignmentScores: {
      stoicism: 45,
      buddhism: 30,
      existentialism: 25
    },
    choicePatterns: [
      {
        pattern: 'focus_on_control',
        frequency: 3,
        traditions: ['stoicism']
      },
      {
        pattern: 'accept_impermanence',
        frequency: 2,
        traditions: ['buddhism']
      }
    ],
    dominantTraditions: [
      { tradition: 'stoicism', score: 45 },
      { tradition: 'buddhism', score: 30 },
      { tradition: 'existentialism', score: 25 }
    ]
  };

  it('should render profile information', () => {
    render(<PhilosophicalProfileView profile={mockProfile} />);

    expect(screen.getByText(/Philosophical Profile/i)).toBeInTheDocument();
  });

  it('should display alignment scores', () => {
    render(<PhilosophicalProfileView profile={mockProfile} />);

    expect(screen.getAllByText(/Stoicism/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/45%/).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/Buddhism/i).length).toBeGreaterThan(0);
    expect(screen.getAllByText(/30%/).length).toBeGreaterThan(0);
  });

  it('should display dominant traditions', () => {
    render(<PhilosophicalProfileView profile={mockProfile} />);

    expect(screen.getByText(/Dominant Traditions/i)).toBeInTheDocument();
    expect(screen.getAllByText(/Stoicism/i).length).toBeGreaterThan(0);
  });

  it('should display choice patterns', () => {
    render(<PhilosophicalProfileView profile={mockProfile} />);

    expect(screen.getByText(/Choice Patterns/i)).toBeInTheDocument();
    expect(screen.getByText(/focus_on_control/i)).toBeInTheDocument();
    expect(screen.getAllByText(/3/).length).toBeGreaterThan(0);
  });

  it('should handle empty profile', () => {
    const emptyProfile: PhilosophicalProfileData = {
      alignmentScores: {},
      choicePatterns: [],
      dominantTraditions: []
    };

    render(<PhilosophicalProfileView profile={emptyProfile} />);

    expect(screen.getByText(/Philosophical Profile/i)).toBeInTheDocument();
  });

  it('should display all alignment scores', () => {
    const fullProfile: PhilosophicalProfileData = {
      alignmentScores: {
        stoicism: 50,
        buddhism: 40,
        existentialism: 30,
        confucianism: 20
      },
      choicePatterns: [],
      dominantTraditions: []
    };

    render(<PhilosophicalProfileView profile={fullProfile} />);

    expect(screen.getByText(/50/i)).toBeInTheDocument();
    expect(screen.getByText(/40/i)).toBeInTheDocument();
    expect(screen.getByText(/30/i)).toBeInTheDocument();
  });
});

