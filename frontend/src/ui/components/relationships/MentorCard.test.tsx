import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MentorCard } from './MentorCard';
import type { Mentor } from '@/types/mentors';
import type { RelationshipData } from '@/types/relationships';

describe('MentorCard', () => {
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
    progressionHistory: []
  };

  it('should render mentor information', () => {
    render(
      <MentorCard
        mentor={mockMentor}
        relationship={mockRelationship}
        onSelect={vi.fn()}
      />
    );

    expect(screen.getByText('Marcus')).toBeInTheDocument();
    expect(screen.getByText('The Stoic Elder')).toBeInTheDocument();
    expect(screen.getByText('Lost everything, found peace')).toBeInTheDocument();
  });

  it('should display relationship level', () => {
    render(
      <MentorCard
        mentor={mockMentor}
        relationship={mockRelationship}
        onSelect={vi.fn()}
      />
    );

    expect(screen.getByText(/Student/)).toBeInTheDocument();
    expect(screen.getByText(/Relationship Level/)).toBeInTheDocument();
  });

  it('should display relationship stats', () => {
    render(
      <MentorCard
        mentor={mockMentor}
        relationship={mockRelationship}
        onSelect={vi.fn()}
      />
    );

    expect(screen.getByText(/Understanding:/)).toBeInTheDocument();
    expect(screen.getByText(/45\/100/)).toBeInTheDocument();
    expect(screen.getByText(/Trust:/)).toBeInTheDocument();
    expect(screen.getByText(/38\/100/)).toBeInTheDocument();
    expect(screen.getByText(/Impact:/)).toBeInTheDocument();
    expect(screen.getByText(/42\/100/)).toBeInTheDocument();
  });

  it('should show "Not Yet Met" for mentors without relationship', () => {
    render(
      <MentorCard
        mentor={mockMentor}
        onSelect={vi.fn()}
      />
    );

    expect(screen.getByText(/Not yet met/i)).toBeInTheDocument();
  });

  it('should call onSelect when Select Mentor button is clicked', async () => {
    const user = userEvent.setup();
    const onSelect = vi.fn();

    render(
      <MentorCard
        mentor={mockMentor}
        relationship={mockRelationship}
        onSelect={onSelect}
      />
    );

    const button = screen.getByText('Select Mentor');
    await user.click(button);
    expect(onSelect).toHaveBeenCalledTimes(1);
  });

  it('should call onViewDetails when Details button is clicked', async () => {
    const user = userEvent.setup();
    const onViewDetails = vi.fn();

    render(
      <MentorCard
        mentor={mockMentor}
        relationship={mockRelationship}
        onSelect={vi.fn()}
        onViewDetails={onViewDetails}
      />
    );

    const button = screen.getByText('Details');
    await user.click(button);
    expect(onViewDetails).toHaveBeenCalledTimes(1);
  });

  it('should show "Current Mentor" when isCurrentMentor is true', () => {
    render(
      <MentorCard
        mentor={mockMentor}
        relationship={mockRelationship}
        isCurrentMentor={true}
        onSelect={vi.fn()}
      />
    );

    expect(screen.getByText('Current')).toBeInTheDocument();
    expect(screen.getByText('Current Mentor')).toBeInTheDocument();
  });

  it('should disable Select button when isCurrentMentor is true', () => {
    render(
      <MentorCard
        mentor={mockMentor}
        relationship={mockRelationship}
        isCurrentMentor={true}
        onSelect={vi.fn()}
      />
    );

    const button = screen.getByText('Current Mentor');
    expect(button).toBeDisabled();
  });

  it('should display correct level colors', () => {
    const { rerender } = render(
      <MentorCard
        mentor={mockMentor}
        relationship={{ ...mockRelationship, level: 1 }}
        onSelect={vi.fn()}
      />
    );
    expect(screen.getByText(/Acquaintance/)).toBeInTheDocument();

    rerender(
      <MentorCard
        mentor={mockMentor}
        relationship={{ ...mockRelationship, level: 3 }}
        onSelect={vi.fn()}
      />
    );
    expect(screen.getByText(/Friend/)).toBeInTheDocument();

    rerender(
      <MentorCard
        mentor={mockMentor}
        relationship={{ ...mockRelationship, level: 4 }}
        onSelect={vi.fn()}
      />
    );
    expect(screen.getByText(/Confidant/)).toBeInTheDocument();
  });

  it('should handle missing onSelect gracefully', () => {
    render(
      <MentorCard
        mentor={mockMentor}
        relationship={mockRelationship}
      />
    );

    expect(screen.queryByText('Select Mentor')).not.toBeInTheDocument();
  });
});

