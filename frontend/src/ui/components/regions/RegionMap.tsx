import React from 'react';
import type { Region, RegionStateData } from '@/types/regions';
import { RegionCard, type RegionFeature } from './RegionCard';
import { AttentionAllocator } from '@/core/time/AttentionAllocator';
import './RegionMap.css';

// Travel cost constant
const TRAVEL_COST = AttentionAllocator.getActivityCost('travel');

interface RegionMapProps {
  regions: Region[];
  currentRegionId: string | null;
  onRegionSelect: (regionId: string) => void;
  regionStates?: Map<string, { hasChanges: boolean; state?: RegionStateData }>;
  relationshipLevels?: Map<string, number>; // mentor_id -> relationship_level
  availableInvestigations?: Map<string, number>; // region_id -> count
}

const getRegionFeatures = (
  region: Region,
  regionState?: RegionStateData,
  relationshipLevel?: number,
  availableInvestigationCount?: number
): RegionFeature[] => {
  const features: RegionFeature[] = [];
  
  // Mentor feature
  if (region.mentor_id) {
    const hasRelationship = relationshipLevel !== undefined && relationshipLevel >= 1;
    features.push({
      type: 'mentor',
      available: hasRelationship,
      unlockRequirement: !hasRelationship ? {
        type: 'relationship_level',
        value: 1,
        current: relationshipLevel || 0
      } : undefined
    });
  }
  
  // Locations feature
  if (region.locations && region.locations.length > 0) {
    // Calculate total visit count by summing visitCount from all locations
    const totalVisitCount = regionState 
      ? Object.values(regionState.locations || {}).reduce((total, loc) => {
          return total + (loc?.visitCount || 0);
        }, 0)
      : 0;
    // Count how many unique locations have been visited
    const uniqueVisitedCount = regionState 
      ? Object.values(regionState.locations || {}).filter(loc => loc && loc.visited).length
      : 0;
    const hasVisited = uniqueVisitedCount > 0 || totalVisitCount > 0;
    features.push({
      type: 'locations',
      available: hasVisited,
      count: region.locations.length,
      unlockRequirement: !hasVisited ? {
        type: 'visit_count',
        value: 1,
        current: totalVisitCount  // Use total visit count (sum of all location visits)
      } : undefined
    });
  }
  
  // Investigations feature
  if (availableInvestigationCount !== undefined && availableInvestigationCount > 0) {
    features.push({
      type: 'investigations',
      available: true,
      count: availableInvestigationCount
    });
  }
  
  return features;
};

export const RegionMap: React.FC<RegionMapProps> = ({
  regions,
  currentRegionId,
  onRegionSelect,
  regionStates = new Map(),
  relationshipLevels = new Map(),
  availableInvestigations = new Map()
}) => {
  return (
    <div className="region-map" role="region" aria-label="World map">
      <div className="region-map__container">
        {regions.map((region) => {
          const state = regionStates.get(region.id);
          const relationshipLevel = region.mentor_id 
            ? relationshipLevels.get(region.mentor_id) 
            : undefined;
          const investigationCount = availableInvestigations.get(region.id);
          // Calculate total visit count by summing visitCount from all locations
          const visitCount = state?.state 
            ? Object.values(state.state.locations || {}).reduce((total, loc) => {
                return total + (loc?.visitCount || 0);
              }, 0)
            : 0;
          
          const features = getRegionFeatures(
            region,
            state?.state,
            relationshipLevel,
            investigationCount
          );
          
          return (
            <RegionCard
              key={region.id}
              region={region}
              isCurrent={region.id === currentRegionId}
              hasChanges={state?.hasChanges || false}
              travelCost={TRAVEL_COST}
              onClick={() => onRegionSelect(region.id)}
              features={features}
              relationshipLevel={relationshipLevel}
              visitCount={visitCount}
            />
          );
        })}
      </div>
    </div>
  );
};

