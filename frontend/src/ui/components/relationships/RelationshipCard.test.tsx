import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { RelationshipCard } from './RelationshipCard';
import type { RelationshipData } from '@/types/relationships';
import type { Mentor } from '@/types/mentors';

describe('RelationshipCard', () => {
  const mockMentor: Mentor = {
    id: 'marcus',
    name: 'Marcus',
    title: 'The Stoic Elder',
    description: 'Lost everything, found peace',
    philosophy: 'stoicism',
    traits: ['calm', 'wise'],
    core_beliefs: ['control', 'virtue'],
    speech_patterns: {
      vocabulary: ['control', 'virtue'],
      tone: 'calm',
      question_style: 'reflective'
    }
  };

  const mockRelationship: RelationshipData = {
    mentorId: 'marcus',
    understanding: 45,
    trust: 38,
    impact: 42,
    level: 2,
    lastUpdated: '2025-01-10T10:00:00Z',
    progressionHistory: [
      {
        level: 1,
        timestamp: '2025-01-09T10:00:00Z',
        trigger: 'initial_meeting'
      },
      {
        level: 2,
        timestamp: '2025-01-10T10:00:00Z',
        trigger: 'dialogue_exchange'
      }
    ]
  };

  it('should render relationship information', () => {
    render(
      <RelationshipCard
        relationship={mockRelationship}
        mentor={mockMentor}
      />
    );

    expect(screen.getByText('Marcus')).toBeInTheDocument();
    expect(screen.getByText(/Student/)).toBeInTheDocument();
  });

  it('should display relationship stats', () => {
    render(
      <RelationshipCard
        relationship={mockRelationship}
        mentor={mockMentor}
      />
    );

    expect(screen.getByText(/45/)).toBeInTheDocument();
    expect(screen.getByText(/38/)).toBeInTheDocument();
    expect(screen.getByText(/42/)).toBeInTheDocument();
  });

  it('should display progression history', () => {
    render(
      <RelationshipCard
        relationship={mockRelationship}
        mentor={mockMentor}
      />
    );

    expect(screen.getByText(/Progression History/i)).toBeInTheDocument();
    expect(screen.getByText(/Level 1/i)).toBeInTheDocument();
    expect(screen.getByText(/Level 2/i)).toBeInTheDocument();
  });

  it('should call onViewDetails when button is clicked', async () => {
    const user = userEvent.setup();
    const onViewDetails = vi.fn();

    render(
      <RelationshipCard
        relationship={mockRelationship}
        mentor={mockMentor}
        onViewDetails={onViewDetails}
      />
    );

    const button = screen.getByText(/View Details/i);
    await user.click(button);
    expect(onViewDetails).toHaveBeenCalledTimes(1);
  });

  it('should handle empty progression history', () => {
    const relationshipWithoutHistory: RelationshipData = {
      ...mockRelationship,
      progressionHistory: []
    };

    render(
      <RelationshipCard
        relationship={relationshipWithoutHistory}
        mentor={mockMentor}
      />
    );

    expect(screen.queryByText(/Progression History/i)).not.toBeInTheDocument();
  });

  it('should display all relationship levels correctly', () => {
    const levels = [1, 2, 3, 4];
    const levelNames = ['Acquaintance', 'Student', 'Friend', 'Confidant'];

    levels.forEach((level, index) => {
      const { unmount } = render(
        <RelationshipCard
          relationship={{ ...mockRelationship, level }}
          mentor={mockMentor}
        />
      );
      expect(screen.getByText(new RegExp(levelNames[index]))).toBeInTheDocument();
      unmount();
    });
  });
});

