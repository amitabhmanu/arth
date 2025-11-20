import React from 'react';
import { useTimeStore } from '@/store/timeStore';
import './AttentionPointsDisplay.css';

interface AttentionPointsDisplayProps {
  onClick?: () => void;
  compact?: boolean;
}

export const AttentionPointsDisplay: React.FC<AttentionPointsDisplayProps> = ({
  onClick,
  compact = false
}) => {
  const { manager } = useTimeStore();
  
  if (!manager) {
    return null;
  }

  const allocation = manager.getAllocation();
  const remaining = manager.getRemainingPoints();
  const used = allocation.usedAttentionPoints;
  const total = allocation.totalAttentionPoints;
  const percentage = (used / total) * 100;

  // Determine color based on remaining points
  let colorClass = 'attention-points--green';
  if (remaining <= 1) {
    colorClass = 'attention-points--red';
  } else if (remaining <= 2) {
    colorClass = 'attention-points--yellow';
  }

  const displayClass = compact ? 'attention-points--compact' : '';

  return (
    <div
      className={`attention-points ${colorClass} ${displayClass}`}
      onClick={onClick}
      role={onClick ? "button" : "status"}
      tabIndex={onClick ? 0 : undefined}
      onKeyDown={onClick ? (e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          onClick();
        }
      } : undefined}
      aria-label={`Attention points: ${remaining} of ${total} remaining`}
    >
      {compact ? (
        <>
          <span className="attention-points__label">Attention Points</span>
          <span className="attention-points__value">
            <span className="attention-points__remaining">{remaining}</span>
            <span className="attention-points__separator">/</span>
            <span className="attention-points__total">{total}</span>
          </span>
        </>
      ) : (
        <>
          <div className="attention-points__label">Attention Points</div>
          <div className="attention-points__value">
            <span className="attention-points__remaining">{remaining}</span>
            <span className="attention-points__separator">/</span>
            <span className="attention-points__total">{total}</span>
          </div>
          <div className="attention-points__bar">
            <div
              className="attention-points__bar-fill"
              style={{ width: `${percentage}%` }}
              aria-hidden="true"
            />
          </div>
        </>
      )}
    </div>
  );
};

