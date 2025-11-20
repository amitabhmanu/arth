import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { WisdomIcon } from './WisdomIcon';
import { useTipsStore } from '@/store/tipsStore';

// Mock the tips config
vi.mock('@/config/tips', () => ({
  getTipById: (tipId: string) => {
    if (tipId === 'test-tip') {
      return {
        id: 'test-tip',
        title: 'Test Tip',
        content: 'Test content',
        icon: '💭',
        screen: 'test',
        position: 'top-right',
      };
    }
    return undefined;
  },
}));

describe('WisdomIcon', () => {
  beforeEach(() => {
    // Reset store state
    useTipsStore.setState({
      dismissedTips: new Set<string>(),
      showTips: true,
    });
  });

  it('should render icon button', () => {
    render(<WisdomIcon tipId="test-tip" />);
    
    const button = screen.getByLabelText('Show guidance');
    expect(button).toBeInTheDocument();
  });

  it('should not render when tip does not exist', () => {
    const { container } = render(<WisdomIcon tipId="non-existent-tip" />);
    expect(container.firstChild).toBeNull();
  });

  it('should show wisdom card when clicked', async () => {
    const user = userEvent.setup();
    render(<WisdomIcon tipId="test-tip" />);
    
    const button = screen.getByLabelText('Show guidance');
    await user.click(button);
    
    await waitFor(() => {
      expect(screen.getByText('Test Tip')).toBeInTheDocument();
      expect(screen.getByText('Test content')).toBeInTheDocument();
    });
  });

  it('should hide wisdom card when clicked again', async () => {
    const user = userEvent.setup();
    render(<WisdomIcon tipId="test-tip" />);
    
    const button = screen.getByLabelText('Show guidance');
    
    // Open card
    await user.click(button);
    await waitFor(() => {
      expect(screen.getByText('Test Tip')).toBeInTheDocument();
    });
    
    // Close card
    await user.click(button);
    await waitFor(() => {
      expect(screen.queryByText('Test Tip')).not.toBeInTheDocument();
    });
  });

  it('should dismiss tip when card is dismissed', async () => {
    const user = userEvent.setup();
    render(<WisdomIcon tipId="test-tip" />);
    
    const button = screen.getByLabelText('Show guidance');
    await user.click(button);
    
    await waitFor(() => {
      expect(screen.getByText('Test Tip')).toBeInTheDocument();
    });
    
    const dismissButton = screen.getByLabelText('Dismiss');
    await user.click(dismissButton);
    
    // Card should be dismissed
    expect(useTipsStore.getState().isTipDismissed('test-tip')).toBe(true);
  });

  it('should show indicator when tip has not been dismissed', () => {
    const { container } = render(<WisdomIcon tipId="test-tip" />);
    
    const indicator = container.querySelector('.wisdom-icon__indicator');
    expect(indicator).toBeInTheDocument();
  });

  it('should not show indicator when tip has been dismissed', () => {
    useTipsStore.getState().dismissTip('test-tip');
    
    const { container } = render(<WisdomIcon tipId="test-tip" />);
    
    const indicator = container.querySelector('.wisdom-icon__indicator');
    expect(indicator).not.toBeInTheDocument();
  });

  it('should apply has-tip class when tip is not dismissed', () => {
    const { container } = render(<WisdomIcon tipId="test-tip" />);
    
    const button = container.querySelector('.wisdom-icon--has-tip');
    expect(button).toBeInTheDocument();
  });

  it('should not apply has-tip class when tip is dismissed', () => {
    useTipsStore.getState().dismissTip('test-tip');
    
    const { container } = render(<WisdomIcon tipId="test-tip" />);
    
    const button = container.querySelector('.wisdom-icon--has-tip');
    expect(button).not.toBeInTheDocument();
  });

  it('should still show icon when tips are globally disabled but tip was dismissed', () => {
    useTipsStore.getState().dismissTip('test-tip');
    useTipsStore.getState().toggleShowTips(); // Disable tips
    
    render(<WisdomIcon tipId="test-tip" />);
    
    const button = screen.getByLabelText('Show guidance');
    expect(button).toBeInTheDocument();
  });

  it('should apply custom className', () => {
    const { container } = render(<WisdomIcon tipId="test-tip" className="custom-class" />);
    
    const button = container.querySelector('.custom-class');
    expect(button).toBeInTheDocument();
  });

  it('should use correct position prop', async () => {
    const user = userEvent.setup();
    const { container } = render(<WisdomIcon tipId="test-tip" position="bottom-right" />);
    
    const button = screen.getByLabelText('Show guidance');
    await user.click(button);
    
    await waitFor(() => {
      const card = container.querySelector('.wisdom-card--bottom-right');
      expect(card).toBeInTheDocument();
    });
  });
});

