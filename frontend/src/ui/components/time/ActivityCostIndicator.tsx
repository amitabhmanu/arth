import React from 'react';
import { useTimeStore } from '@/store/timeStore';
import { AttentionAllocator } from '@/core/time/AttentionAllocator';
import './ActivityCostIndicator.css';

interface ActivityCostIndicatorProps {
  activityType: 'dialogue' | 'exploration' | 'travel' | 'reflection' | 'study' | 'meditation' | 'observation';
  showWarning?: boolean;
}

export const ActivityCostIndicator: React.FC<ActivityCostIndicatorProps> = ({
  activityType,
  showWarning = true
}) => {
  const { manager } = useTimeStore();
  
  if (!manager) {
    return null;
  }

  const cost = AttentionAllocator.getActivityCost(activityType);
  const remaining = manager.getRemainingPoints();
  const canAfford = manager.canPerformActivity(cost);

  return (
    <div className={`activity-cost ${!canAfford && showWarning ? 'activity-cost--warning' : ''}`}>
      <span className="activity-cost__label">Cost:</span>
      <span className="activity-cost__value">
        {cost} point{cost !== 1 ? 's' : ''}
      </span>
      {!canAfford && showWarning && (
        <span className="activity-cost__warning" role="alert">
          Insufficient points
        </span>
      )}
      {canAfford && remaining - cost <= 1 && (
        <span className="activity-cost__low" role="status">
          Low points remaining
        </span>
      )}
    </div>
  );
};

