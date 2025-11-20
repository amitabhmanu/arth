import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { RelationshipUpdateIndicator } from './RelationshipUpdateIndicator';

describe('RelationshipUpdateIndicator', () => {
  it('should render relationship update deltas', () => {
    render(
      <RelationshipUpdateIndicator
        understandingDelta={5}
        trustDelta={3}
        impactDelta={4}
        levelChanged={false}
        onDismiss={vi.fn()}
      />
    );

    expect(screen.getByText(/\+5/i)).toBeInTheDocument();
    expect(screen.getByText(/\+3/i)).toBeInTheDocument();
    expect(screen.getByText(/\+4/i)).toBeInTheDocument();
  });

  it('should display negative deltas', () => {
    render(
      <RelationshipUpdateIndicator
        understandingDelta={-2}
        trustDelta={-1}
        impactDelta={-3}
        levelChanged={false}
        onDismiss={vi.fn()}
      />
    );

    expect(screen.getByText(/-2/i)).toBeInTheDocument();
    expect(screen.getByText(/-1/i)).toBeInTheDocument();
    expect(screen.getByText(/-3/i)).toBeInTheDocument();
  });

  it('should show level change notification when levelChanged is true', () => {
    render(
      <RelationshipUpdateIndicator
        understandingDelta={10}
        trustDelta={8}
        impactDelta={12}
        levelChanged={true}
        onDismiss={vi.fn()}
      />
    );

    expect(screen.getByText(/Relationship Level Increased/i)).toBeInTheDocument();
  });

  it('should not show level change notification when levelChanged is false', () => {
    render(
      <RelationshipUpdateIndicator
        understandingDelta={5}
        trustDelta={3}
        impactDelta={4}
        levelChanged={false}
        onDismiss={vi.fn()}
      />
    );

    expect(screen.queryByText(/Relationship Level Increased/i)).not.toBeInTheDocument();
  });

  it('should call onDismiss when dismiss button is clicked', async () => {
    const user = userEvent.setup();
    const onDismiss = vi.fn();

    render(
      <RelationshipUpdateIndicator
        understandingDelta={5}
        trustDelta={3}
        impactDelta={4}
        levelChanged={false}
        onDismiss={onDismiss}
      />
    );

    const dismissButton = screen.getByRole('button', { name: /dismiss/i });
    await user.click(dismissButton);
    expect(onDismiss).toHaveBeenCalledTimes(1);
  });

  it('should display zero deltas', () => {
    const { container } = render(
      <RelationshipUpdateIndicator
        understandingDelta={0}
        trustDelta={0}
        impactDelta={0}
        levelChanged={true}
        onDismiss={vi.fn()}
      />
    );

    // When levelChanged is true, component should render even with zero deltas
    expect(container.firstChild).toBeInTheDocument();
  });
});

