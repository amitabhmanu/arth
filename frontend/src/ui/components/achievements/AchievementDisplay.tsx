import React from 'react';
import type { Achievement } from '@/types/achievements';
import './AchievementDisplay.css';

interface AchievementDisplayProps {
  achievement: Achievement;
  showDetails?: boolean;
}

export const AchievementDisplay: React.FC<AchievementDisplayProps> = ({
  achievement,
  showDetails = false
}) => {
  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'short',
      day: 'numeric'
    });
  };

  return (
    <div className="achievement-display">
      <div className="achievement-display__header">
        <div className="achievement-display__icon">🏆</div>
        <div className="achievement-display__info">
          <h3 className="achievement-display__type">
            {achievement.achievementType.replace(/_/g, ' ').replace(/\b\w/g, l => l.toUpperCase())}
          </h3>
          {showDetails && (
            <p className="achievement-display__date">
              Unlocked: {formatDate(achievement.unlockedAt)}
            </p>
          )}
        </div>
      </div>
      {showDetails && Object.keys(achievement.metadata).length > 0 && (
        <div className="achievement-display__metadata">
          {Object.entries(achievement.metadata).map(([key, value]) => (
            <div key={key} className="achievement-display__meta-item">
              <span className="achievement-display__meta-key">{key}:</span>
              <span className="achievement-display__meta-value">{String(value)}</span>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

