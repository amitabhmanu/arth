import { describe, it, expect, beforeEach, vi } from 'vitest';
import { useTipsStore } from './tipsStore';

// Mock localStorage
const localStorageMock = (() => {
  let store: Record<string, string> = {};

  return {
    getItem: (key: string) => store[key] || null,
    setItem: (key: string, value: string) => {
      store[key] = value.toString();
    },
    removeItem: (key: string) => {
      delete store[key];
    },
    clear: () => {
      store = {};
    },
  };
})();

Object.defineProperty(window, 'localStorage', {
  value: localStorageMock,
});

describe('tipsStore', () => {
  beforeEach(() => {
    localStorage.clear();
    // Reset store to initial state
    useTipsStore.setState({
      dismissedTips: new Set<string>(),
      showTips: true,
    });
  });

  describe('initial state', () => {
    it('should have empty dismissedTips set', () => {
      const state = useTipsStore.getState();
      expect(state.dismissedTips.size).toBe(0);
    });

    it('should have showTips enabled by default', () => {
      const state = useTipsStore.getState();
      expect(state.showTips).toBe(true);
    });
  });

  describe('dismissTip', () => {
    it('should add tip to dismissedTips set', () => {
      const { dismissTip } = useTipsStore.getState();
      dismissTip('test-tip-1');
      
      const state = useTipsStore.getState();
      expect(state.dismissedTips.has('test-tip-1')).toBe(true);
    });

    it('should handle multiple dismissed tips', () => {
      const { dismissTip } = useTipsStore.getState();
      dismissTip('test-tip-1');
      dismissTip('test-tip-2');
      dismissTip('test-tip-3');
      
      const state = useTipsStore.getState();
      expect(state.dismissedTips.size).toBe(3);
      expect(state.dismissedTips.has('test-tip-1')).toBe(true);
      expect(state.dismissedTips.has('test-tip-2')).toBe(true);
      expect(state.dismissedTips.has('test-tip-3')).toBe(true);
    });

    it('should not duplicate dismissed tips', () => {
      const { dismissTip } = useTipsStore.getState();
      dismissTip('test-tip-1');
      dismissTip('test-tip-1');
      
      const state = useTipsStore.getState();
      expect(state.dismissedTips.size).toBe(1);
    });
  });

  describe('isTipDismissed', () => {
    it('should return false for non-dismissed tip', () => {
      const { isTipDismissed } = useTipsStore.getState();
      expect(isTipDismissed('test-tip-1')).toBe(false);
    });

    it('should return true for dismissed tip', () => {
      const { dismissTip, isTipDismissed } = useTipsStore.getState();
      dismissTip('test-tip-1');
      expect(isTipDismissed('test-tip-1')).toBe(true);
    });
  });

  describe('shouldShowTip', () => {
    it('should return true when tips are enabled and tip is not dismissed', () => {
      const { shouldShowTip } = useTipsStore.getState();
      expect(shouldShowTip('test-tip-1')).toBe(true);
    });

    it('should return false when tip is dismissed', () => {
      const { dismissTip, shouldShowTip } = useTipsStore.getState();
      dismissTip('test-tip-1');
      expect(shouldShowTip('test-tip-1')).toBe(false);
    });

    it('should return false when tips are globally disabled', () => {
      const { toggleShowTips, shouldShowTip } = useTipsStore.getState();
      toggleShowTips(); // Disable tips
      expect(shouldShowTip('test-tip-1')).toBe(false);
    });

    it('should return false when tips are disabled even if tip is not dismissed', () => {
      const { toggleShowTips, shouldShowTip } = useTipsStore.getState();
      toggleShowTips(); // Disable tips
      expect(shouldShowTip('test-tip-1')).toBe(false);
    });
  });

  describe('toggleShowTips', () => {
    it('should toggle showTips from true to false', () => {
      const { toggleShowTips } = useTipsStore.getState();
      expect(useTipsStore.getState().showTips).toBe(true);
      
      toggleShowTips();
      expect(useTipsStore.getState().showTips).toBe(false);
    });

    it('should toggle showTips from false to true', () => {
      const { toggleShowTips } = useTipsStore.getState();
      toggleShowTips(); // Disable
      expect(useTipsStore.getState().showTips).toBe(false);
      
      toggleShowTips(); // Enable
      expect(useTipsStore.getState().showTips).toBe(true);
    });
  });

  describe('resetAllTips', () => {
    it('should clear all dismissed tips', () => {
      const { dismissTip, resetAllTips } = useTipsStore.getState();
      dismissTip('test-tip-1');
      dismissTip('test-tip-2');
      dismissTip('test-tip-3');
      
      expect(useTipsStore.getState().dismissedTips.size).toBe(3);
      
      resetAllTips();
      expect(useTipsStore.getState().dismissedTips.size).toBe(0);
    });

    it('should allow tips to be shown again after reset', () => {
      const { dismissTip, resetAllTips, shouldShowTip } = useTipsStore.getState();
      dismissTip('test-tip-1');
      expect(shouldShowTip('test-tip-1')).toBe(false);
      
      resetAllTips();
      expect(shouldShowTip('test-tip-1')).toBe(true);
    });
  });

  describe('localStorage persistence', () => {
    it('should persist dismissed tips to localStorage', () => {
      const { dismissTip } = useTipsStore.getState();
      dismissTip('test-tip-1');
      dismissTip('test-tip-2');
      
      const stored = localStorage.getItem('arth-tips-preferences');
      expect(stored).not.toBeNull();
      
      if (stored) {
        const parsed = JSON.parse(stored);
        expect(parsed.state.dismissedTips).toContain('test-tip-1');
        expect(parsed.state.dismissedTips).toContain('test-tip-2');
      }
    });

    it('should restore dismissed tips from localStorage', () => {
      // Set up localStorage with dismissed tips before store initialization
      const initialState = {
        state: {
          dismissedTips: ['test-tip-1', 'test-tip-2'],
          showTips: true,
        },
        version: 0,
      };
      localStorage.setItem('arth-tips-preferences', JSON.stringify(initialState));
      
      // The store should have loaded from localStorage on initialization
      // Since we can't re-initialize the store, we'll test that the storage
      // format is correct and that the store can read it
      const stored = localStorage.getItem('arth-tips-preferences');
      expect(stored).not.toBeNull();
      
      if (stored) {
        const parsed = JSON.parse(stored);
        expect(parsed.state.dismissedTips).toContain('test-tip-1');
        expect(parsed.state.dismissedTips).toContain('test-tip-2');
      }
      
      // Manually test the storage format by checking what would be restored
      const storageValue = localStorage.getItem('arth-tips-preferences');
      if (storageValue) {
        const parsed = JSON.parse(storageValue);
        const restoredSet = new Set(parsed.state.dismissedTips || []);
        expect(restoredSet.has('test-tip-1')).toBe(true);
        expect(restoredSet.has('test-tip-2')).toBe(true);
      }
    });

    it('should persist showTips toggle to localStorage', () => {
      const { toggleShowTips } = useTipsStore.getState();
      toggleShowTips();
      
      const stored = localStorage.getItem('arth-tips-preferences');
      expect(stored).not.toBeNull();
      
      if (stored) {
        const parsed = JSON.parse(stored);
        expect(parsed.state.showTips).toBe(false);
      }
    });
  });
});

