import React, { useEffect, useState } from 'react';
import { timeApi } from '@/services/api/time';
import type { AttentionProgressionData } from '@/types/time';
import './AttentionProgressionDisplay.css';

interface AttentionProgressionDisplayProps {
  sessionId: string;
}

export const AttentionProgressionDisplay: React.FC<AttentionProgressionDisplayProps> = ({
  sessionId
}) => {
  const [progression, setProgression] = useState<AttentionProgressionData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    loadProgression();
  }, [sessionId]);

  const loadProgression = async () => {
    try {
      setLoading(true);
      setError(null);
      const data = await timeApi.getProgression(sessionId);
      setProgression(data);
    } catch (err: any) {
      setError(err.message || 'Failed to load progression');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="attention-progression-display">Loading...</div>;
  }

  if (error) {
    return <div className="attention-progression-display attention-progression-display--error">{error}</div>;
  }

  if (!progression) {
    return null;
  }

  return (
    <div className="attention-progression-display">
      <h3 className="attention-progression-display__title">Attention Point Progression</h3>
      <div className="attention-progression-display__stats">
        <div className="attention-progression-display__stat">
          <span className="attention-progression-display__stat-label">Base Points:</span>
          <span className="attention-progression-display__stat-value">{progression.basePoints}</span>
        </div>
        {progression.bonusPoints > 0 && (
          <div className="attention-progression-display__stat">
            <span className="attention-progression-display__stat-label">Bonus Points:</span>
            <span className="attention-progression-display__stat-value attention-progression-display__stat-value--bonus">
              +{progression.bonusPoints}
            </span>
          </div>
        )}
        <div className="attention-progression-display__stat attention-progression-display__stat--total">
          <span className="attention-progression-display__stat-label">Total Points:</span>
          <span className="attention-progression-display__stat-value attention-progression-display__stat-value--total">
            {progression.totalPoints}
          </span>
        </div>
      </div>
      {progression.unlockedAchievements.length > 0 && (
        <div className="attention-progression-display__achievements">
          <p className="attention-progression-display__achievements-label">
            Unlocked Achievements: {progression.unlockedAchievements.length}
          </p>
        </div>
      )}
    </div>
  );
};

