import React, { useEffect, useState } from 'react';
import type { Consequence } from '@/types/worldState';
import './ConsequenceFeedback.css';

interface ConsequenceFeedbackProps {
  consequences: Consequence[];
  onDismiss?: () => void;
  autoDismissDelay?: number; // milliseconds
}

export const ConsequenceFeedback: React.FC<ConsequenceFeedbackProps> = ({
  consequences,
  onDismiss,
  autoDismissDelay = 5000
}) => {
  const [visible, setVisible] = useState(true);

  useEffect(() => {
    if (consequences.length === 0) {
      setVisible(false);
      return;
    }

    setVisible(true);
    const timer = setTimeout(() => {
      setVisible(false);
      onDismiss?.();
    }, autoDismissDelay);

    return () => clearTimeout(timer);
  }, [consequences, autoDismissDelay, onDismiss]);

  if (!visible || consequences.length === 0) {
    return null;
  }

  const immediateConsequences = consequences.filter(c => c.type === 'immediate');

  if (immediateConsequences.length === 0) {
    return null;
  }

  return (
    <div 
      className="consequence-feedback"
      role="alert"
      aria-live="polite"
      aria-atomic="true"
    >
      <div className="consequence-feedback__header">
        <span className="consequence-feedback__icon" aria-hidden="true">✨</span>
        <h3 className="consequence-feedback__title">World Change</h3>
        <button
          className="consequence-feedback__close"
          onClick={() => {
            setVisible(false);
            onDismiss?.();
          }}
          aria-label="Dismiss"
        >
          ×
        </button>
      </div>
      <ul className="consequence-feedback__list">
        {immediateConsequences.map((consequence) => (
          <li key={consequence.id} className="consequence-feedback__item">
            {consequence.effects.map((effect, idx) => (
              <div key={idx} className="consequence-feedback__effect">
                <span className="consequence-feedback__region">{effect.regionId}:</span>
                <span className="consequence-feedback__changes">
                  {Object.entries(effect.changes).map(([key, value]) => (
                    <span key={key} className="consequence-feedback__change">
                      {key}: {String(value)}
                    </span>
                  ))}
                </span>
              </div>
            ))}
          </li>
        ))}
      </ul>
    </div>
  );
};

