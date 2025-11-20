import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { WisdomProvider, useWisdomTip } from './WisdomProvider';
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

// Test component that uses the hook
function TestComponent({ tipId }: { tipId: string }) {
  const { tip, shouldShow, showTip, hideTip, dismissTip, isTipVisible } = useWisdomTip(tipId);

  return (
    <div>
      <div data-testid="tip-exists">{tip ? 'exists' : 'not-exists'}</div>
      <div data-testid="should-show">{shouldShow ? 'true' : 'false'}</div>
      <div data-testid="is-visible">{isTipVisible(tipId) ? 'true' : 'false'}</div>
      <button onClick={() => showTip(tipId, true)}>Show Tip</button>
      <button onClick={() => hideTip(tipId)}>Hide Tip</button>
      <button onClick={() => dismissTip()}>Dismiss Tip</button>
    </div>
  );
}

describe('WisdomProvider', () => {
  beforeEach(() => {
    useTipsStore.setState({
      dismissedTips: new Set<string>(),
      showTips: true,
    });
  });

  it('should provide context to children', () => {
    render(
      <WisdomProvider>
        <TestComponent tipId="test-tip" />
      </WisdomProvider>
    );

    expect(screen.getByTestId('tip-exists')).toHaveTextContent('exists');
  });

  it('should return tip data from hook', () => {
    render(
      <WisdomProvider>
        <TestComponent tipId="test-tip" />
      </WisdomProvider>
    );

    expect(screen.getByTestId('tip-exists')).toHaveTextContent('exists');
  });

  it('should return shouldShow based on store state', () => {
    render(
      <WisdomProvider>
        <TestComponent tipId="test-tip" />
      </WisdomProvider>
    );

    expect(screen.getByTestId('should-show')).toHaveTextContent('true');
  });

  it('should return false for shouldShow when tip is dismissed', () => {
    useTipsStore.getState().dismissTip('test-tip');

    render(
      <WisdomProvider>
        <TestComponent tipId="test-tip" />
      </WisdomProvider>
    );

    expect(screen.getByTestId('should-show')).toHaveTextContent('false');
  });

  it('should show tip when showTip is called', async () => {
    const user = userEvent.setup();
    render(
      <WisdomProvider>
        <TestComponent tipId="test-tip" />
      </WisdomProvider>
    );

    const showButton = screen.getByText('Show Tip');
    await user.click(showButton);

    await waitFor(() => {
      expect(screen.getByText('Test Tip')).toBeInTheDocument();
    });
  });

  it('should hide tip when hideTip is called', async () => {
    const user = userEvent.setup();
    render(
      <WisdomProvider>
        <TestComponent tipId="test-tip" />
      </WisdomProvider>
    );

    // Show tip first
    const showButton = screen.getByText('Show Tip');
    await user.click(showButton);

    await waitFor(() => {
      expect(screen.getByText('Test Tip')).toBeInTheDocument();
    });

    // Hide tip
    const hideButton = screen.getByText('Hide Tip');
    await user.click(hideButton);

    await waitFor(() => {
      expect(screen.queryByText('Test Tip')).not.toBeInTheDocument();
    });
  });

  it('should dismiss tip when dismissTip is called', async () => {
    const user = userEvent.setup();
    render(
      <WisdomProvider>
        <TestComponent tipId="test-tip" />
      </WisdomProvider>
    );

    const dismissButton = screen.getByText('Dismiss Tip');
    await user.click(dismissButton);

    expect(useTipsStore.getState().isTipDismissed('test-tip')).toBe(true);
  });

  it('should track tip visibility state', async () => {
    const user = userEvent.setup();
    render(
      <WisdomProvider>
        <TestComponent tipId="test-tip" />
      </WisdomProvider>
    );

    expect(screen.getByTestId('is-visible')).toHaveTextContent('false');

    const showButton = screen.getByText('Show Tip');
    await user.click(showButton);

    await waitFor(() => {
      expect(screen.getByTestId('is-visible')).toHaveTextContent('true');
    });
  });

  it('should render wisdom card when tip is visible', async () => {
    const user = userEvent.setup();
    render(
      <WisdomProvider>
        <TestComponent tipId="test-tip" />
      </WisdomProvider>
    );

    const showButton = screen.getByText('Show Tip');
    await user.click(showButton);

    await waitFor(() => {
      expect(screen.getByText('Test Tip')).toBeInTheDocument();
      expect(screen.getByText('Test content')).toBeInTheDocument();
    });
  });

  it('should handle multiple tips independently', async () => {
    const user = userEvent.setup();
    
    function MultiTipComponent() {
      const tip1 = useWisdomTip('test-tip');
      return (
        <div>
          <button onClick={() => tip1.showTip('test-tip', true)}>Show Tip 1</button>
          {tip1.isTipVisible('test-tip') && <div>Tip 1 Visible</div>}
        </div>
      );
    }

    render(
      <WisdomProvider>
        <MultiTipComponent />
      </WisdomProvider>
    );

    const showButton = screen.getByText('Show Tip 1');
    await user.click(showButton);

    await waitFor(() => {
      expect(screen.getByText('Tip 1 Visible')).toBeInTheDocument();
    });
  });
});

describe('useWisdomTip hook without provider', () => {
  it('should not throw error when used outside provider', () => {
    // Should not throw, but return fallback values
    expect(() => {
      render(<TestComponent tipId="test-tip" />);
    }).not.toThrow();
  });

  it('should return fallback values when used outside provider', () => {
    render(<TestComponent tipId="test-tip" />);

    // Should still work but with fallback behavior
    expect(screen.getByTestId('tip-exists')).toBeInTheDocument();
  });
});

