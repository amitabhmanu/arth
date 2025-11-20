import { describe, it, expect, vi, beforeEach, afterEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { WisdomCard } from './WisdomCard';

describe('WisdomCard', () => {
  const mockOnDismiss = vi.fn();
  const defaultProps = {
    tipId: 'test-tip',
    title: 'Test Title',
    content: 'Test content for the wisdom card',
    onDismiss: mockOnDismiss,
  };

  beforeEach(() => {
    mockOnDismiss.mockClear();
  });

  it('should render with default props', async () => {
    render(<WisdomCard {...defaultProps} />);
    
    await waitFor(
      () => {
        expect(screen.getByText('Test Title')).toBeInTheDocument();
        expect(screen.getByText('Test content for the wisdom card')).toBeInTheDocument();
      },
      { timeout: 1000 }
    );
  });

  it('should render with custom icon', async () => {
    render(<WisdomCard {...defaultProps} icon="🌊" />);
    
    await waitFor(
      () => {
        const icon = screen.getByText('🌊');
        expect(icon).toBeInTheDocument();
      },
      { timeout: 1000 }
    );
  });

  it('should use default icon when not provided', async () => {
    render(<WisdomCard {...defaultProps} />);
    
    await waitFor(
      () => {
        const icon = screen.getByText('💭');
        expect(icon).toBeInTheDocument();
      },
      { timeout: 1000 }
    );
  });

  it('should apply top-right position class', async () => {
    const { container } = render(<WisdomCard {...defaultProps} position="top-right" />);
    
    await waitFor(
      () => {
        const card = container.querySelector('.wisdom-card--top-right');
        expect(card).toBeInTheDocument();
      },
      { timeout: 1000 }
    );
  });

  it('should apply bottom-right position class', async () => {
    const { container } = render(<WisdomCard {...defaultProps} position="bottom-right" />);
    
    await waitFor(
      () => {
        const card = container.querySelector('.wisdom-card--bottom-right');
        expect(card).toBeInTheDocument();
      },
      { timeout: 1000 }
    );
  });

  it('should call onDismiss when close button is clicked', async () => {
    const user = userEvent.setup();
    render(<WisdomCard {...defaultProps} />);
    
    await waitFor(
      () => {
        expect(screen.getByLabelText('Dismiss')).toBeInTheDocument();
      },
      { timeout: 1000 }
    );
    
    const closeButton = screen.getByLabelText('Dismiss');
    await user.click(closeButton);
    
    expect(mockOnDismiss).toHaveBeenCalledTimes(1);
  });

  it('should not render when visible is false', () => {
    const { container } = render(<WisdomCard {...defaultProps} visible={false} />);
    
    // Card should not be in the DOM
    expect(container.querySelector('.wisdom-card')).not.toBeInTheDocument();
  });

  it('should have proper ARIA attributes', async () => {
    render(<WisdomCard {...defaultProps} />);
    
    await waitFor(
      () => {
        const card = screen.getByRole('dialog');
        expect(card).toHaveAttribute('aria-labelledby', 'wisdom-title-test-tip');
        expect(card).toHaveAttribute('aria-describedby', 'wisdom-content-test-tip');
      },
      { timeout: 1000 }
    );
  });

  it('should have accessible title and content', async () => {
    render(<WisdomCard {...defaultProps} />);
    
    await waitFor(
      () => {
        const title = screen.getByText('Test Title');
        expect(title).toHaveAttribute('id', 'wisdom-title-test-tip');
        
        const content = screen.getByText('Test content for the wisdom card');
        expect(content).toHaveAttribute('id', 'wisdom-content-test-tip');
      },
      { timeout: 1000 }
    );
  });

  it('should handle visibility changes', async () => {
    const { rerender } = render(<WisdomCard {...defaultProps} visible={true} />);
    
    await waitFor(
      () => {
        expect(screen.getByText('Test Title')).toBeInTheDocument();
      },
      { timeout: 1000 }
    );
    
    rerender(<WisdomCard {...defaultProps} visible={false} />);
    
    // Wait for animation to complete (300ms)
    await new Promise((resolve) => setTimeout(resolve, 350));
    
    await waitFor(
      () => {
        expect(screen.queryByText('Test Title')).not.toBeInTheDocument();
      },
      { timeout: 1000 }
    );
  });

  it('should apply visible animation class when visible', async () => {
    const { container } = render(<WisdomCard {...defaultProps} visible={true} />);
    
    // Wait for animation to trigger (10ms delay)
    await new Promise((resolve) => setTimeout(resolve, 50));
    
    await waitFor(
      () => {
        const card = container.querySelector('.wisdom-card--visible');
        expect(card).toBeInTheDocument();
      },
      { timeout: 1000 }
    );
  });
});

