import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { achievementsApi } from '@/services/api/achievements';
import { AchievementDisplay } from '@/ui/components/achievements/AchievementDisplay';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import type { Achievement } from '@/types/achievements';
import './AchievementsScreen.css';

export function AchievementsScreen() {
  const navigate = useNavigate();
  const { sessionId } = useParams<{ sessionId: string }>();
  const [achievements, setAchievements] = useState<Achievement[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [checking, setChecking] = useState(false);

  useEffect(() => {
    if (sessionId) {
      loadAchievements();
    }
  }, [sessionId]);

  const loadAchievements = async () => {
    if (!sessionId) return;
    
    try {
      setLoading(true);
      setError(null);
      const data = await achievementsApi.getAchievements(sessionId);
      setAchievements(data);
    } catch (err: any) {
      setError(err.message || 'Failed to load achievements');
    } finally {
      setLoading(false);
    }
  };

  const handleCheckAchievements = async () => {
    if (!sessionId || checking) return;
    
    try {
      setChecking(true);
      setError(null);
      const newlyUnlocked = await achievementsApi.checkAchievements(sessionId);
      if (newlyUnlocked.length > 0) {
        await loadAchievements(); // Reload to show new achievements
        alert(`Unlocked ${newlyUnlocked.length} new achievement(s)!`);
      } else {
        alert('No new achievements unlocked.');
      }
    } catch (err: any) {
      setError(err.message || 'Failed to check achievements');
    } finally {
      setChecking(false);
    }
  };

  const handleBack = () => {
    if (sessionId) {
      navigate(`/game/${sessionId}`);
    } else {
      navigate('/menu');
    }
  };

  if (loading) {
    return (
      <div className="achievements-screen">
        <LoadingSpinner />
      </div>
    );
  }

  return (
    <div className="achievements-screen">
      <div className="achievements-screen__header">
        <h1 className="achievements-screen__title">Achievements</h1>
        <div className="achievements-screen__actions">
          <Button onClick={handleCheckAchievements} disabled={checking} variant="secondary">
            {checking ? 'Checking...' : 'Check for New Achievements'}
          </Button>
          <Button onClick={handleBack} variant="secondary">Back</Button>
        </div>
      </div>

      {error && (
        <div className="achievements-screen__error">
          <ErrorMessage message={error} />
        </div>
      )}

      <div className="achievements-screen__content">
        {achievements.length === 0 ? (
          <div className="achievements-screen__empty">
            <p>No achievements unlocked yet.</p>
            <p className="achievements-screen__empty-hint">
              Continue playing to unlock achievements!
            </p>
          </div>
        ) : (
          <div className="achievements-screen__list">
            {achievements.map(achievement => (
              <AchievementDisplay
                key={achievement.id}
                achievement={achievement}
                showDetails={true}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

