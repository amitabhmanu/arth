import React, { useState } from 'react';
import { Sparkles } from 'lucide-react';
import { useTipsStore } from '@/store/tipsStore';
import { getTipById } from '@/config/tips';
import { WisdomCard } from './WisdomCard';
import './WisdomIcon.css';

export interface WisdomIconProps {
  tipId: string;
  position?: 'top-right' | 'bottom-right';
  className?: string;
}

export function WisdomIcon({ tipId, position = 'top-right', className = '' }: WisdomIconProps) {
  const [isCardVisible, setIsCardVisible] = useState(false);
  const { shouldShowTip, dismissTip, isTipDismissed } = useTipsStore();
  const tip = getTipById(tipId);

  if (!tip) {
    return null;
  }

  const hasBeenDismissed = isTipDismissed(tipId);
  const shouldShow = shouldShowTip(tipId);

  const handleClick = () => {
    setIsCardVisible(!isCardVisible);
  };

  const handleDismiss = () => {
    dismissTip(tipId);
    setIsCardVisible(false);
  };

  // Don't show icon if tips are globally disabled
  if (!shouldShow && hasBeenDismissed) {
    // Still show icon if dismissed, so user can re-open it
    return (
      <>
        <button
          type="button"
          onClick={handleClick}
          className={`wisdom-icon ${className}`}
          aria-label="Show guidance"
          title="Show guidance"
        >
          <Sparkles className="wisdom-icon__symbol" aria-hidden="true" />
        </button>
        {isCardVisible && (
          <WisdomCard
            tipId={tip.id}
            title={tip.title}
            content={tip.content}
            icon={tip.icon}
            position={position}
            onDismiss={handleDismiss}
            visible={isCardVisible}
          />
        )}
      </>
    );
  }

  // Show icon with indicator if tip hasn't been dismissed
  return (
    <>
      <button
        type="button"
        onClick={handleClick}
        className={`wisdom-icon ${hasBeenDismissed ? '' : 'wisdom-icon--has-tip'} ${className}`}
        aria-label="Show guidance"
        title="Show guidance"
      >
        <Sparkles className="wisdom-icon__symbol" aria-hidden="true" />
        {!hasBeenDismissed && (
          <span className="wisdom-icon__indicator" aria-hidden="true"></span>
        )}
      </button>
      {isCardVisible && (
        <WisdomCard
          tipId={tip.id}
          title={tip.title}
          content={tip.content}
          icon={tip.icon}
          position={position}
          onDismiss={handleDismiss}
          visible={isCardVisible}
        />
      )}
    </>
  );
}

