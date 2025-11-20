import React, { useEffect, useState } from 'react';
import './WisdomCard.css';

export interface WisdomCardProps {
  tipId: string;
  title: string;
  content: string;
  icon?: string;
  position?: 'top-right' | 'bottom-right';
  onDismiss: () => void;
  visible?: boolean;
}

export function WisdomCard({
  tipId,
  title,
  content,
  icon = '💭',
  position = 'top-right',
  onDismiss,
  visible = true,
}: WisdomCardProps) {
  const [isVisible, setIsVisible] = useState(visible);
  const [isAnimating, setIsAnimating] = useState(false);

  useEffect(() => {
    if (visible) {
      setIsVisible(true);
      // Trigger animation after a brief delay
      setTimeout(() => setIsAnimating(true), 10);
    } else {
      setIsAnimating(false);
      // Wait for animation to complete before hiding
      setTimeout(() => setIsVisible(false), 300);
    }
  }, [visible]);

  if (!isVisible) {
    return null;
  }

  const positionClass = position === 'top-right' ? 'wisdom-card--top-right' : 'wisdom-card--bottom-right';
  const animationClass = isAnimating ? 'wisdom-card--visible' : 'wisdom-card--hidden';

  return (
    <div
      className={`wisdom-card ${positionClass} ${animationClass}`}
      role="dialog"
      aria-labelledby={`wisdom-title-${tipId}`}
      aria-describedby={`wisdom-content-${tipId}`}
    >
      <div className="wisdom-card__header">
        <div className="wisdom-card__icon-title">
          <span className="wisdom-card__icon" aria-hidden="true">
            {icon}
          </span>
          <h3 id={`wisdom-title-${tipId}`} className="wisdom-card__title">
            {title}
          </h3>
        </div>
        <button
          className="wisdom-card__close"
          onClick={onDismiss}
          aria-label="Dismiss"
          type="button"
        >
          ×
        </button>
      </div>
      <div id={`wisdom-content-${tipId}`} className="wisdom-card__content">
        {content}
      </div>
    </div>
  );
}

