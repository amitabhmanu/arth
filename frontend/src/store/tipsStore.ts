import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface TipsStore {
  dismissedTips: Set<string>;
  showTips: boolean;

  dismissTip: (tipId: string) => void;
  isTipDismissed: (tipId: string) => boolean;
  shouldShowTip: (tipId: string) => boolean;
  toggleShowTips: () => void;
  resetAllTips: () => void;
}

// Helper to convert Set to/from array for localStorage
const setToArray = (set: Set<string>): string[] => Array.from(set);
const arrayToSet = (arr: string[]): Set<string> => new Set(arr);

export const useTipsStore = create<TipsStore>()(
  persist(
    (set, get) => ({
      dismissedTips: new Set<string>(),
      showTips: true,

      dismissTip: (tipId: string) => {
        set((state) => {
          const newDismissed = new Set(state.dismissedTips);
          newDismissed.add(tipId);
          return { dismissedTips: newDismissed };
        });
      },

      isTipDismissed: (tipId: string) => {
        return get().dismissedTips.has(tipId);
      },

      shouldShowTip: (tipId: string) => {
        const { showTips, dismissedTips } = get();
        return showTips && !dismissedTips.has(tipId);
      },

      toggleShowTips: () => {
        set((state) => ({ showTips: !state.showTips }));
      },

      resetAllTips: () => {
        set({ dismissedTips: new Set<string>() });
      },
    }),
    {
      name: 'arth-tips-preferences',
      storage: {
        getItem: (name) => {
          const str = localStorage.getItem(name);
          if (!str) return null;
          try {
            const parsed = JSON.parse(str);
            return {
              ...parsed,
              state: {
                ...parsed.state,
                dismissedTips: arrayToSet(parsed.state.dismissedTips || []),
              },
            };
          } catch {
            return null;
          }
        },
        setItem: (name, value) => {
          const toStore = {
            ...value,
            state: {
              ...value.state,
              dismissedTips: setToArray(value.state.dismissedTips),
            },
          };
          localStorage.setItem(name, JSON.stringify(toStore));
        },
        removeItem: (name) => localStorage.removeItem(name),
      },
    }
  )
);

