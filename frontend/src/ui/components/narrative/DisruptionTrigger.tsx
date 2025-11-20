import React, { useState } from 'react';
import { Button } from '@/ui/components/common/Button';
import type { DisruptionTrigger as DisruptionTriggerType } from '@/services/api/narrative';
import './DisruptionTrigger.css';

interface DisruptionTriggerProps {
  trigger: DisruptionTriggerType;
  onConfirm: (playerResponse?: string) => void;
  onCancel?: () => void;
  isLoading?: boolean;
}

export function DisruptionTrigger({
  trigger,
  onConfirm,
  onCancel,
  isLoading = false,
}: DisruptionTriggerProps) {
  const [playerResponse, setPlayerResponse] = useState('');

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onConfirm(playerResponse.trim() || undefined);
  };

  return (
    <div className="disruption-trigger" role="dialog" aria-labelledby="disruption-trigger-title">
      <div className="disruption-trigger-content">
        <h2 id="disruption-trigger-title" className="disruption-trigger-title">
          {trigger.name}
        </h2>
        <p className="disruption-trigger-description">{trigger.description}</p>
        <p className="disruption-trigger-prompt">{trigger.prompt}</p>

        <form onSubmit={handleSubmit} className="disruption-trigger-form">
          <label htmlFor="player-response" className="disruption-trigger-label">
            Your response (optional):
          </label>
          <textarea
            id="player-response"
            value={playerResponse}
            onChange={(e) => setPlayerResponse(e.target.value)}
            placeholder="Share what brought you here, or leave blank to continue..."
            rows={4}
            className="disruption-trigger-input"
          />

          <div className="disruption-trigger-actions">
            {onCancel && (
              <Button
                type="button"
                onClick={onCancel}
                variant="secondary"
                disabled={isLoading}
              >
                Go Back
              </Button>
            )}
            <Button
              type="submit"
              variant="primary"
              disabled={isLoading}
            >
              {isLoading ? 'Beginning...' : 'Continue'}
            </Button>
          </div>
        </form>
      </div>
    </div>
  );
}

