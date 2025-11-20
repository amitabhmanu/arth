import type { Region, RegionStateData, LocationStateData, VisualChange } from '../../types/regions';

export class RegionManager {
  private regions: Map<string, Region> = new Map();
  private regionStates: Map<string, RegionStateData> = new Map();

  getRegion(regionId: string): Region | undefined {
    return this.regions.get(regionId);
  }

  getAllRegions(): Region[] {
    return Array.from(this.regions.values());
  }

  setRegions(regions: Region[]): void {
    this.regions.clear();
    for (const region of regions) {
      this.regions.set(region.id, region);
    }
  }

  getRegionState(regionId: string): RegionStateData | undefined {
    return this.regionStates.get(regionId);
  }

  updateRegionState(regionId: string, changes: Record<string, any>): void {
    const currentState = this.regionStates.get(regionId) || {
      regionId,
      state: {},
      visualChanges: [],
      locations: {},
      lastUpdated: new Date().toISOString()
    };

    this.regionStates.set(regionId, {
      ...currentState,
      state: {
        ...currentState.state,
        ...changes
      },
      lastUpdated: new Date().toISOString()
    });
  }

  addVisualChange(regionId: string, change: Omit<VisualChange, 'id' | 'timestamp'>): void {
    const currentState = this.regionStates.get(regionId) || {
      regionId,
      state: {},
      visualChanges: [],
      locations: {},
      lastUpdated: new Date().toISOString()
    };

    const visualChanges = [...currentState.visualChanges];
    visualChanges.push({
      id: `change_${visualChanges.length + 1}`,
      ...change,
      timestamp: new Date().toISOString()
    });

    this.regionStates.set(regionId, {
      ...currentState,
      visualChanges,
      lastUpdated: new Date().toISOString()
    });
  }

  visitLocation(regionId: string, locationId: string): void {
    const currentState = this.regionStates.get(regionId) || {
      regionId,
      state: {},
      visualChanges: [],
      locations: {},
      lastUpdated: new Date().toISOString()
    };

    const location = currentState.locations[locationId] || {
      locationId,
      state: {},
      visited: false,
      visitCount: 0,
      lastVisited: null
    };

    currentState.locations[locationId] = {
      ...location,
      visited: true,
      visitCount: location.visitCount + 1,
      lastVisited: new Date().toISOString()
    };

    this.regionStates.set(regionId, {
      ...currentState,
      lastUpdated: new Date().toISOString()
    });
  }

  setRegionState(regionId: string, state: RegionStateData): void {
    this.regionStates.set(regionId, state);
  }
}

