import React, { useEffect, useState, useMemo } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useRegionStore } from '@/store/regionStore';
import { useTimeStore } from '@/store/timeStore';
import { useToastStore } from '@/store/toastStore';
import { useRelationshipStore } from '@/store/relationshipStore';
import { useInvestigationStore } from '@/store/investigationStore';
import { useWisdomTip } from '@/ui/components/common/WisdomProvider';
import { WisdomIcon } from '@/ui/components/common/WisdomIcon';
import { RegionMap } from '@/ui/components/regions/RegionMap';
import { RegionView } from '@/ui/components/regions/RegionView';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import type { Region } from '@/types/regions';
import { AttentionAllocator } from '@/core/time/AttentionAllocator';
import './RegionSelectionScreen.css';

// Travel cost constant
const TRAVEL_COST = AttentionAllocator.getActivityCost('travel');

export function RegionSelectionScreen() {
  const navigate = useNavigate();
  const { sessionId } = useParams<{ sessionId: string }>();
  const { 
    regions, 
    currentRegionId, 
    manager,
    isLoading, 
    error, 
    loadRegions, 
    travelToRegion,
    visitLocation,
    loadRegionState,
    regionStateUpdateCounter // Use this to trigger re-computation of regionStates
  } = useRegionStore();
  const { manager: timeManager, loadTimeAllocation } = useTimeStore();
  const { showToast } = useToastStore();
  const { loadRelationships, getAllRelationships } = useRelationshipStore();
  const { loadAvailable, state: investigationState } = useInvestigationStore();
  const [selectedRegion, setSelectedRegion] = useState<Region | null>(null);
  const [traveling, setTraveling] = useState(false);
  
  // Wisdom tips
  const introTip = useWisdomTip('regions-intro');
  const explorationTip = useWisdomTip('regions-exploration');

  useEffect(() => {
    if (sessionId) {
      loadRegions(sessionId);
      loadTimeAllocation(sessionId);
      loadRelationships(sessionId).catch(err => {
        console.warn('Failed to load relationships:', err);
      });
    }
  }, [sessionId, loadRegions, loadTimeAllocation, loadRelationships]);

  // Load region state for current region on mount
  useEffect(() => {
    if (sessionId && currentRegionId) {
      loadRegionState(sessionId, currentRegionId).catch(err => {
        console.warn('Failed to load current region state:', err);
      });
    }
  }, [sessionId, currentRegionId, loadRegionState]);

  // Load available investigations for all regions
  useEffect(() => {
    if (sessionId && regions.length > 0) {
      // Load investigations for each region
      regions.forEach(region => {
        const observations: string[] = [];
        if (region.description) {
          observations.push(...region.description.toLowerCase().split(/\s+/));
        }
        region.locations.forEach(location => {
          if (location.description) {
            observations.push(...location.description.toLowerCase().split(/\s+/));
          }
        });
        loadAvailable(sessionId, region.id, observations).catch(err => {
          console.warn(`Failed to load investigations for ${region.id}:`, err);
        });
      });
    }
  }, [sessionId, regions, loadAvailable]);

  // Auto-show intro tip on first visit
  useEffect(() => {
    if (introTip.shouldShow && introTip.tip && !introTip.isTipVisible('regions-intro')) {
      introTip.showTip('regions-intro', true);
    }
  }, [introTip]);

  // Show exploration tip when no region selected, hide when region is selected
  useEffect(() => {
    if (currentRegionId || selectedRegion) {
      // Hide tip if user has a current region or has selected a region
      if (explorationTip.isTipVisible('regions-exploration')) {
        explorationTip.hideTip('regions-exploration');
      }
    } else if (explorationTip.shouldShow && !explorationTip.isTipVisible('regions-exploration')) {
      // Show tip only when no region is selected and no region is currently selected
      explorationTip.showTip('regions-exploration', true);
    }
  }, [currentRegionId, selectedRegion, explorationTip]);

  useEffect(() => {
    if (selectedRegion && sessionId) {
      loadRegionState(sessionId, selectedRegion.id);
    }
  }, [selectedRegion, sessionId, loadRegionState]);

  const handleRegionSelect = (regionId: string) => {
    const region = regions.find(r => r.id === regionId);
    setSelectedRegion(region || null);
  };

  const handleTravel = async () => {
    if (!selectedRegion || !sessionId || traveling) return;

    const remainingPoints = timeManager?.getRemainingPoints() || 0;
    if (remainingPoints < TRAVEL_COST) {
      showToast(`Insufficient attention points for travel (need ${TRAVEL_COST}, have ${remainingPoints})`, 'error');
      return;
    }

    setTraveling(true);
    try {
      await travelToRegion(sessionId, selectedRegion.id);
      // Reload regions to update current region display
      await loadRegions(sessionId);
      await loadTimeAllocation(sessionId);
      // Keep the selected region visible to show they successfully traveled
      // The region will now show as "current" in the UI
      } catch (err: any) {
        showToast(err.message || 'Failed to travel to region', 'error');
      } finally {
      setTraveling(false);
    }
  };

  const handleLocationSelect = async (locationId: string) => {
    if (!selectedRegion || !sessionId) return;
    
    // If we're in the current region, just visit the location
    if (selectedRegion.id === currentRegionId) {
      try {
        const result = await visitLocation(sessionId, selectedRegion.id, locationId);
        
        // Reload time allocation to update attention points
        if (result?.attention_points_used) {
          await loadTimeAllocation(sessionId);
          showToast(`Explored location (used ${result.attention_points_used} attention point)`, 'info');
        }
        
        // Show notifications for triggered events
        if (result?.triggered_events && result.triggered_events.length > 0) {
          result.triggered_events.forEach(event => {
            showToast(`✨ ${event.title}: ${event.description}`, 'success', 7000);
          });
        }
        
        // Show notifications for discoverable investigations
        if (result?.discoverable_investigations && result.discoverable_investigations.length > 0) {
          result.discoverable_investigations.forEach(inv => {
            showToast(`🔍 New investigation available: ${inv.title}`, 'info', 6000);
          });
        }
        
        // Show notifications for unlocks
        if (result?.unlocks && result.unlocks.length > 0) {
          result.unlocks.forEach(unlock => {
            showToast(`🔓 Unlocked: ${unlock}`, 'success', 6000);
          });
        }
        
        // Show success message if nothing special happened
        if (!result?.triggered_events?.length && !result?.unlocks?.length && !result?.discoverable_investigations?.length) {
          showToast(`Visited ${selectedRegion.locations.find(l => l.id === locationId)?.name || 'location'}`, 'info');
        }
        
        // Reload region state to show updated visit count
        await loadRegionState(sessionId, selectedRegion.id);
      } catch (err: any) {
        // Handle both APIError structure (from interceptor) and Axios error structure
        const errorMsg = err.message || err.response?.data?.detail || 'Failed to visit location';
        const status = err.status || err.response?.status;
        console.error('Error visiting location:', err);
        // Check if it's a 404 - endpoint might not exist yet
        if (status === 404) {
          showToast(`Location visit endpoint not found. Please restart the backend server to enable this feature.`, 'error', 8000);
        } else {
          showToast(errorMsg, 'error');
        }
      }
    } else {
      // If not in the region, travel to it and visit the location
      const remainingPoints = timeManager?.getRemainingPoints() || 0;
      if (remainingPoints < TRAVEL_COST) {
        showToast(`Insufficient attention points to travel to this region (need ${TRAVEL_COST}, have ${remainingPoints})`, 'error');
        return;
      }
      
      setTraveling(true);
      try {
        await travelToRegion(sessionId, selectedRegion.id, locationId);
        // Reload regions to update current region display
        await loadRegions(sessionId);
        await loadTimeAllocation(sessionId);
        // Reload region state to show updated visit count
        await loadRegionState(sessionId, selectedRegion.id);
      } catch (err: any) {
        showToast(err.message || 'Failed to travel to location', 'error');
      } finally {
        setTraveling(false);
      }
    }
  };

  const handleBack = () => {
    if (sessionId) {
      navigate(`/game/${sessionId}`);
    } else {
      navigate('/menu');
    }
  };

  // Create relationship levels map (mentor_id -> relationship_level)
  const relationshipLevels = useMemo(() => {
    const relationships = getAllRelationships();
    const map = new Map<string, number>();
    relationships.forEach(rel => {
      map.set(rel.mentorId, rel.level);
    });
    return map;
  }, [getAllRelationships]);

  // Create available investigations map (region_id -> count)
  const availableInvestigations = useMemo(() => {
    const map = new Map<string, number>();
    // Group investigations by region
    investigationState.available.forEach(inv => {
      const regionId = inv.discovery_trigger?.region;
      if (regionId) {
        map.set(regionId, (map.get(regionId) || 0) + 1);
      }
    });
    return map;
  }, [investigationState.available]);

  // Create region states map with full state data
  // Include regionStateUpdateCounter in dependencies to trigger re-computation when state is loaded
  const regionStates = useMemo(() => {
    return new Map(
      regions.map(region => {
        const state = manager?.getRegionState(region.id);
        return [region.id, { 
          hasChanges: (state?.visualChanges?.length || 0) > 0,
          state: state
        }];
      })
    );
  }, [regions, manager, regionStateUpdateCounter]);

  if (isLoading && regions.length === 0) {
    return (
      <div className="region-selection-screen">
        <LoadingSpinner />
      </div>
    );
  }

  if (error && regions.length === 0) {
    return (
      <div className="region-selection-screen">
        <ErrorMessage message={error} />
        <Button onClick={handleBack}>Back</Button>
      </div>
    );
  }

  return (
    <div className="region-selection-screen">
      <div className="region-selection-screen__header">
        <h1 className="region-selection-screen__title">World Map</h1>
        <div className="region-selection-screen__actions" style={{ display: 'flex', gap: '0.5rem', alignItems: 'center' }}>
          <WisdomIcon tipId="regions-intro" position="top-right" />
          <Button onClick={handleBack} variant="secondary">Back</Button>
        </div>
      </div>

      <div className="region-selection-screen__content">
        <div className="region-selection-screen__map">
          <RegionMap
            regions={regions}
            currentRegionId={currentRegionId}
            onRegionSelect={handleRegionSelect}
            regionStates={regionStates}
            relationshipLevels={relationshipLevels}
            availableInvestigations={availableInvestigations}
          />
        </div>

        {selectedRegion && sessionId && (
          <div className="region-selection-screen__details">
            <RegionView
              sessionId={sessionId}
              region={selectedRegion}
              regionState={manager?.getRegionState(selectedRegion.id)}
              onLocationSelect={handleLocationSelect}
            />
            <div className="region-selection-screen__actions">
              {selectedRegion.id !== currentRegionId && (
                <>
                  <p className="region-selection-screen__travel-cost">
                    Travel Cost: {TRAVEL_COST} attention point{TRAVEL_COST !== 1 ? 's' : ''}
                    {timeManager && (
                      <span className="region-selection-screen__remaining">
                        {' '}({timeManager.getRemainingPoints()} remaining)
                      </span>
                    )}
                  </p>
                  <Button
                    onClick={handleTravel}
                    disabled={traveling || (timeManager?.getRemainingPoints() || 0) < TRAVEL_COST}
                    variant="primary"
                  >
                    {traveling ? 'Traveling...' : 'Travel to Region'}
                  </Button>
                </>
              )}
              {selectedRegion.id === currentRegionId && (
                <p className="region-selection-screen__current-message">
                  You are currently in this region
                </p>
              )}
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

