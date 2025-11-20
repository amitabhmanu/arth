import { describe, it, expect, beforeEach } from 'vitest';
import { RegionManager } from './RegionManager';
import type { Region, RegionStateData } from '@/types/regions';

describe('RegionManager', () => {
  let manager: RegionManager;

  beforeEach(() => {
    manager = new RegionManager();
  });

  it('should set and get regions', () => {
    const regions: Region[] = [
      {
        id: 'mountain_monasteries',
        name: 'Mountain Monasteries',
        description: 'Ancient temples',
        philosophy: 'buddhism',
        locations: []
      }
    ];

    manager.setRegions(regions);
    const allRegions = manager.getAllRegions();

    expect(allRegions.length).toBe(1);
    expect(allRegions[0].id).toBe('mountain_monasteries');
  });

  it('should update region state', () => {
    const regionId = 'mountain_monasteries';
    const changes = { mood: 'contemplative', visitor_count: 1 };

    manager.updateRegionState(regionId, changes);
    const state = manager.getRegionState(regionId);

    expect(state).toBeDefined();
    expect(state?.state.mood).toBe('contemplative');
    expect(state?.state.visitor_count).toBe(1);
  });

  it('should add visual changes', () => {
    const regionId = 'mountain_monasteries';
    const change = {
      description: 'A new path has appeared',
      visualIndicator: 'new_path'
    };

    manager.addVisualChange(regionId, change);
    const state = manager.getRegionState(regionId);

    expect(state?.visualChanges.length).toBe(1);
    expect(state?.visualChanges[0].description).toBe('A new path has appeared');
  });

  it('should track location visits', () => {
    const regionId = 'mountain_monasteries';
    const locationId = 'temple_garden';

    manager.visitLocation(regionId, locationId);
    const state = manager.getRegionState(regionId);

    expect(state?.locations[locationId]).toBeDefined();
    expect(state?.locations[locationId].visited).toBe(true);
    expect(state?.locations[locationId].visitCount).toBe(1);

    // Visit again
    manager.visitLocation(regionId, locationId);
    const updatedState = manager.getRegionState(regionId);
    expect(updatedState?.locations[locationId].visitCount).toBe(2);
  });
});

