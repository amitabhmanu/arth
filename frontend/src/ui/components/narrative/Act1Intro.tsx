import React from 'react';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import type { DisruptionTrigger } from '@/services/api/narrative';
import './Act1Intro.css';

interface Act1IntroProps {
  triggers: DisruptionTrigger[];
  selectedTrigger: DisruptionTrigger | null;
  onSelectTrigger: (trigger: DisruptionTrigger) => void;
  onContinue: () => void;
  isLoading?: boolean;
}

export function Act1Intro({
  triggers,
  selectedTrigger,
  onSelectTrigger,
  onContinue,
  isLoading = false,
}: Act1IntroProps) {
  return (
    <div className="act1-intro" role="dialog" aria-labelledby="act1-intro-title">
      <div className="act1-intro-content">
        <h1 id="act1-intro-title" className="act1-intro-title">
          The Disruption
        </h1>
        <p className="act1-intro-description">
          Something has shifted in your world. The foundations you built your life upon feel uncertain.
          This is where your journey begins.
        </p>

        <div className="act1-intro-triggers">
          <h2 className="act1-intro-subtitle">What brought you here?</h2>
          <p className="act1-intro-prompt">
            Choose the disruption that resonates with your experience, or let the story choose for you.
          </p>

          <div className="trigger-list" role="radiogroup" aria-label="Disruption triggers">
            {triggers.map((trigger) => (
              <div
                key={trigger.id}
                className={`trigger-card ${selectedTrigger?.id === trigger.id ? 'selected' : ''}`}
                role="radio"
                aria-checked={selectedTrigger?.id === trigger.id}
                tabIndex={0}
                onClick={() => onSelectTrigger(trigger)}
                onKeyDown={(e) => {
                  if (e.key === 'Enter' || e.key === ' ') {
                    e.preventDefault();
                    onSelectTrigger(trigger);
                  }
                }}
              >
                <h3 className="trigger-name">{trigger.name}</h3>
                <p className="trigger-description">{trigger.description}</p>
                {selectedTrigger?.id === trigger.id && (
                  <div className="trigger-details">
                    <p className="trigger-prompt">{trigger.prompt}</p>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>

        <div className="act1-intro-actions">
          <Button
            onClick={onContinue}
            disabled={!selectedTrigger || isLoading}
            variant="primary"
            size="large"
          >
            {isLoading ? (
              <>
                <LoadingSpinner size="small" />
                <span>Beginning...</span>
              </>
            ) : (
              'Begin Your Journey'
            )}
          </Button>
        </div>
      </div>
    </div>
  );
}

