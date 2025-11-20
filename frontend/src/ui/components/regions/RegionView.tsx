import React, { useEffect, useMemo } from 'react';
import type { Region, RegionStateData } from '@/types/regions';
import { LocationCard } from './LocationCard';
import { InvestigationDiscovery } from '../investigations/InvestigationDiscovery';
import { useInvestigationStore } from '@/store/investigationStore';
import './RegionView.css';

interface RegionViewProps {
  sessionId: string;
  region: Region;
  regionState?: RegionStateData;
  onLocationSelect?: (locationId: string) => void;
}

export const RegionView: React.FC<RegionViewProps> = ({
  sessionId,
  region,
  regionState,
  onLocationSelect
}) => {
  const visualChanges = regionState?.visualChanges || [];
  const { loadAvailable } = useInvestigationStore();

  // Memoize observations calculation to prevent unnecessary recalculations
  const observations = useMemo(() => {
    const regionObservations: string[] = [];
    
    // Add keywords from region description
    if (region.description) {
      regionObservations.push(...region.description.toLowerCase().split(/\s+/));
    }
    
    // Add keywords from locations
    region.locations.forEach(location => {
      if (location.description) {
        regionObservations.push(...location.description.toLowerCase().split(/\s+/));
      }
      if (location.name) {
        regionObservations.push(...location.name.toLowerCase().split(/\s+/));
      }
    });
    
    return regionObservations;
  }, [region.description, region.locations]);

  // Load available investigations for this region
  useEffect(() => {
    if (sessionId) {
      loadAvailable(sessionId, region.id, observations).catch((error) => {
        // Silently handle errors - investigations are optional
        console.warn('Failed to load investigations for region:', error);
      });
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sessionId, region.id, observations]);

  return (
    <div className="region-view">
      <div className="region-view__header">
        <h2 className="region-view__name">{region.name}</h2>
        <p className="region-view__philosophy">{region.philosophy}</p>
      </div>
      
      <p className="region-view__description">{region.description}</p>

      {/* Investigation Discovery Component */}
      <InvestigationDiscovery
        sessionId={sessionId}
        region={region.id}
        observations={observations}
        onInvestigationDiscovered={(investigationId) => {
          // Reload available investigations after discovery
          loadAvailable(sessionId, region.id, observations);
        }}
      />

      {visualChanges.length > 0 && (
        <div className="region-view__changes">
          <h3 className="region-view__changes-title">Recent Changes</h3>
          <ul className="region-view__changes-list">
            {visualChanges.map((change) => (
              <li key={change.id} className="region-view__change-item">
                <span className="region-view__change-indicator">✨</span>
                <span>{change.description}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      <div className="region-view__locations">
        <h3 className="region-view__locations-title">Locations</h3>
        <div className="region-view__locations-grid">
          {region.locations.map((location) => {
            const locationState = regionState?.locations[location.id];
            return (
              <LocationCard
                key={location.id}
                location={location}
                locationState={locationState}
                onClick={() => onLocationSelect?.(location.id)}
              />
            );
          })}
        </div>
      </div>
    </div>
  );
};

