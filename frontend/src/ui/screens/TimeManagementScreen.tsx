import React, { useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useTimeStore } from '@/store/timeStore';
import { useWisdomTip } from '@/ui/components/common/WisdomProvider';
import { WisdomIcon } from '@/ui/components/common/WisdomIcon';
import { AttentionPointsDisplay } from '@/ui/components/time/AttentionPointsDisplay';
import { AttentionProgressionDisplay } from '@/ui/components/time/AttentionProgressionDisplay';
import { TimeAllocationView } from '@/ui/components/time/TimeAllocationView';
import { ActivityCostIndicator } from '@/ui/components/time/ActivityCostIndicator';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import './TimeManagementScreen.css';

const ACTIVITY_COSTS = {
  dialogue: 1,
  exploration: 1,
  travel: 1,
  reflection: 2,
  study: 2, // Reading philosophical texts
  meditation: 1, // Practice mentor teachings
  observation: 0 // Free contemplation
};

export function TimeManagementScreen() {
  const navigate = useNavigate();
  const { sessionId } = useParams<{ sessionId: string }>();
  const { 
    manager,
    isLoading, 
    error, 
    loadTimeAllocation,
    resetDay
  } = useTimeStore();
  const [resetting, setResetting] = React.useState(false);
  
  // Wisdom tips
  const introTip = useWisdomTip('time-management-intro');
  const attentionTip = useWisdomTip('time-attention-points');

  useEffect(() => {
    if (sessionId) {
      loadTimeAllocation(sessionId);
    }
  }, [sessionId, loadTimeAllocation]);

  // Auto-show intro tip on first visit
  useEffect(() => {
    if (introTip.shouldShow && introTip.tip && !introTip.isTipVisible('time-management-intro')) {
      introTip.showTip('time-management-intro', true);
    }
  }, [introTip]);

  // Show attention points tip when low
  useEffect(() => {
    if (!manager) return;
    const allocation = manager.getAllocation();
    const remaining = allocation.totalAttentionPoints - allocation.usedAttentionPoints;
    
    if (remaining <= 2 && attentionTip.shouldShow && !attentionTip.isTipVisible('time-attention-points')) {
      attentionTip.showTip('time-attention-points', true);
    }
  }, [manager, attentionTip]);

  const handleBack = () => {
    if (sessionId) {
      navigate(`/game/${sessionId}`);
    } else {
      navigate('/menu');
    }
  };

  const handleReset = async () => {
    if (!sessionId || resetting) return;
    
    if (!confirm('Reset attention points for a new day? This will clear today\'s activities.')) {
      return;
    }

    setResetting(true);
    try {
      await resetDay(sessionId);
    } catch (err: any) {
      alert(err.message || 'Failed to reset day');
    } finally {
      setResetting(false);
    }
  };

  if (isLoading && !manager) {
    return (
      <div className="time-management-screen">
        <LoadingSpinner />
      </div>
    );
  }

  if (error && !manager) {
    return (
      <div className="time-management-screen">
        <ErrorMessage message={error} />
        <Button onClick={handleBack}>Back</Button>
      </div>
    );
  }

  return (
    <div className="time-management-screen">
      <div className="time-management-screen__header">
        <h1 className="time-management-screen__title">Time Management</h1>
        <div className="time-management-screen__actions" style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          <WisdomIcon tipId="time-management-intro" position="top-right" />
          <Button onClick={handleBack} variant="secondary">Back</Button>
        </div>
      </div>

      <div className="time-management-screen__content">
        <div className="time-management-screen__status">
          <AttentionPointsDisplay />
          {sessionId && (
            <div style={{ marginTop: '1rem' }}>
              <AttentionProgressionDisplay sessionId={sessionId} />
            </div>
          )}
        </div>

        <div className="time-management-screen__allocation">
          <TimeAllocationView />
        </div>

        <div className="time-management-screen__costs">
          <h2 className="time-management-screen__costs-title">Activity Costs</h2>
          <div className="time-management-screen__costs-list">
            {Object.entries(ACTIVITY_COSTS).map(([type, cost]) => (
              <div key={type} className="time-management-screen__cost-item">
                <span className="time-management-screen__cost-type">
                  {type.charAt(0).toUpperCase() + type.slice(1)}
                </span>
                <ActivityCostIndicator 
                  activityType={type as 'dialogue' | 'exploration' | 'travel' | 'reflection' | 'study' | 'meditation' | 'observation'}
                  showWarning={false}
                />
              </div>
            ))}
          </div>
        </div>

        <div className="time-management-screen__actions">
          <Button
            onClick={handleReset}
            disabled={resetting}
            variant="secondary"
          >
            {resetting ? 'Resetting...' : 'Reset Day (Admin)'}
          </Button>
        </div>
      </div>
    </div>
  );
}

