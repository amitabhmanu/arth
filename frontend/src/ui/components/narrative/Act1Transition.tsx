import React from 'react';
import { Button } from '@/ui/components/common/Button';
import type { Act1Transition as Act1TransitionType } from '@/services/api/narrative';
import './Act1Transition.css';

interface Act1TransitionProps {
  transition: Act1TransitionType;
  onContinue: () => void;
}

export function Act1Transition({
  transition,
  onContinue,
}: Act1TransitionProps) {
  const { transition_narrative, celebration, unlocks } = transition;

  return (
    <div className="act1-transition" role="dialog" aria-labelledby="act1-transition-title">
      <div className="act1-transition-content">
        <div className="act1-transition-celebration">
          <h1 id="act1-transition-title" className="act1-transition-title">
            {celebration.title}
          </h1>
          <p className="act1-transition-message">{celebration.message}</p>

          {celebration.achievements && celebration.achievements.length > 0 && (
            <div className="act1-transition-achievements">
              <h2 className="act1-transition-achievements-title">What You've Accomplished:</h2>
              <ul className="act1-transition-achievements-list">
                {celebration.achievements.map((achievement, index) => (
                  <li key={index} className="act1-transition-achievement">
                    {achievement}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>

        <div className="act1-transition-narrative">
          <p className="act1-transition-intro">{transition_narrative.intro}</p>
          <p className="act1-transition-reflection">{transition_narrative.reflection}</p>
          <p className="act1-transition-moment">{transition_narrative.transition_moment}</p>
          <p className="act1-transition-outro">{transition_narrative.outro}</p>
        </div>

        {unlocks && (
          <div className="act1-transition-unlocks">
            <h2 className="act1-transition-unlocks-title">What's Unlocked:</h2>
            <div className="act1-transition-unlocks-content">
              <p className="act1-transition-unlocks-regions">
                <strong>Regions:</strong> {unlocks.regions}
              </p>
              <p className="act1-transition-unlocks-mentors">
                <strong>Mentors:</strong> {unlocks.mentors}
              </p>
              {unlocks.systems && unlocks.systems.length > 0 && (
                <div className="act1-transition-unlocks-systems">
                  <strong>New Systems:</strong>
                  <ul>
                    {unlocks.systems.map((system, index) => (
                      <li key={index}>{system}</li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        )}

        <div className="act1-transition-actions">
          <Button
            onClick={onContinue}
            variant="primary"
            size="large"
          >
            Begin Act II
          </Button>
        </div>
      </div>
    </div>
  );
}

