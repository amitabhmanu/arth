import React from 'react';
import type { Location, LocationStateData } from '@/types/regions';
import './LocationCard.css';

interface LocationCardProps {
  location: Location;
  locationState?: LocationStateData;
  onClick?: () => void;
  hasUnlocks?: boolean;
  unlockThreshold?: number; // Visit count needed for next unlock
}

export const LocationCard: React.FC<LocationCardProps> = ({
  location,
  locationState,
  onClick,
  hasUnlocks = false,
  unlockThreshold
}) => {
  const visited = locationState?.visited || false;
  const visitCount = locationState?.visitCount || 0;

  return (
    <div
      className={`location-card ${visited ? 'location-card--visited' : ''}`}
      onClick={onClick}
      role="button"
      tabIndex={0}
      onKeyDown={(e) => {
        if (e.key === 'Enter' || e.key === ' ') {
          e.preventDefault();
          onClick?.();
        }
      }}
      aria-label={`${location.name} location${visited ? ` (visited ${visitCount} time${visitCount !== 1 ? 's' : ''})` : ''}`}
    >
      <div className="location-card__header">
        <h4 className="location-card__name">{location.name}</h4>
        <div className="location-card__badges">
          {hasUnlocks && (
            <span className="location-card__unlock-badge" aria-label="Has unlocks available" title="This location has unlocks available">
              🔓
            </span>
          )}
          {visited && (
            <span className="location-card__visited-badge" aria-label={`Visited ${visitCount} time${visitCount !== 1 ? 's' : ''}`}>
              ✓
            </span>
          )}
        </div>
      </div>
      <p className="location-card__description">{location.description}</p>
      {visited && visitCount > 0 && (
        <div className="location-card__visit-info">
          Visited {visitCount} time{visitCount !== 1 ? 's' : ''}
          {unlockThreshold && visitCount < unlockThreshold && (
            <span className="location-card__unlock-progress">
              {' '}({visitCount}/{unlockThreshold} visits)
            </span>
          )}
        </div>
      )}
    </div>
  );
};

