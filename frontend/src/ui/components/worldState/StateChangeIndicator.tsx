import React from 'react';
import type { RegionStateData } from '@/types/regions';
import './StateChangeIndicator.css';

interface StateChangeIndicatorProps {
  regionId: string;
  regionState?: RegionStateData;
  showCount?: boolean;
}

export const StateChangeIndicator: React.FC<StateChangeIndicatorProps> = ({
  regionId,
  regionState,
  showCount = false
}) => {
  const changeCount = regionState?.visualChanges?.length || 0;
  const hasChanges = changeCount > 0;

  if (!hasChanges) {
    return null;
  }

  return (
    <span 
      className="state-change-indicator"
      aria-label={`${changeCount} change${changeCount !== 1 ? 's' : ''} in ${regionId}`}
      title={`${changeCount} change${changeCount !== 1 ? 's' : ''} in this region`}
    >
      <span className="state-change-indicator__icon" aria-hidden="true">✨</span>
      {showCount && changeCount > 1 && (
        <span className="state-change-indicator__count">{changeCount}</span>
      )}
    </span>
  );
};

