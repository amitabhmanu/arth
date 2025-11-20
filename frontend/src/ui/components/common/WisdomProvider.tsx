import React, { createContext, useContext, useEffect, useState, ReactNode } from 'react';
import { useTipsStore } from '@/store/tipsStore';
import { getTipById, type TipConfig } from '@/config/tips';
import { WisdomCard } from './WisdomCard';

interface WisdomContextValue {
  showTip: (tipId: string, autoShow?: boolean) => void;
  hideTip: (tipId: string) => void;
  isTipVisible: (tipId: string) => boolean;
}

const WisdomContext = createContext<WisdomContextValue | undefined>(undefined);

export function useWisdomTip(tipId: string) {
  const context = useContext(WisdomContext);
  const { shouldShowTip, dismissTip } = useTipsStore();
  const tip = getTipById(tipId);
  const shouldShow = shouldShowTip(tipId);

  // If no context, return a fallback that still works
  if (!context) {
    return {
      tip,
      shouldShow,
      showTip: () => {},
      hideTip: () => {},
      dismissTip: () => dismissTip(tipId),
      isTipVisible: () => false,
    };
  }

  return {
    tip,
    shouldShow,
    showTip: context.showTip,
    hideTip: context.hideTip,
    dismissTip: () => {
      dismissTip(tipId);
      context.hideTip(tipId);
    },
    isTipVisible: (id: string) => context.isTipVisible(id),
  };
}

interface WisdomProviderProps {
  children: ReactNode;
}

export function WisdomProvider({ children }: WisdomProviderProps) {
  const [visibleTips, setVisibleTips] = useState<Map<string, boolean>>(new Map());
  const { shouldShowTip } = useTipsStore();

  const showTip = (tipId: string, autoShow: boolean = false) => {
    // Only auto-show if tip hasn't been dismissed and tips are enabled
    if (autoShow && !shouldShowTip(tipId)) {
      return;
    }
    setVisibleTips((prev) => {
      const next = new Map(prev);
      next.set(tipId, true);
      return next;
    });
  };

  const hideTip = (tipId: string) => {
    setVisibleTips((prev) => {
      const next = new Map(prev);
      next.set(tipId, false);
      return next;
    });
  };

  const isTipVisible = (tipId: string) => {
    return visibleTips.get(tipId) ?? false;
  };

  const contextValue: WisdomContextValue = {
    showTip,
    hideTip,
    isTipVisible,
  };

  return (
    <WisdomContext.Provider value={contextValue}>
      {children}
      {/* Render visible wisdom cards */}
      {Array.from(visibleTips.entries()).map(([tipId, visible]) => {
        if (!visible) return null;
        const tip = getTipById(tipId);
        if (!tip) return null;

        return (
          <WisdomCard
            key={tipId}
            tipId={tip.id}
            title={tip.title}
            content={tip.content}
            icon={tip.icon}
            position={tip.position}
            onDismiss={() => {
              hideTip(tipId);
              useTipsStore.getState().dismissTip(tipId);
            }}
            visible={visible}
          />
        );
      })}
    </WisdomContext.Provider>
  );
}

