import type { LocationStateData } from '../../types/regions';

export class LocationManager {
  private locations: Map<string, LocationStateData> = new Map();

  getLocation(locationId: string): LocationStateData | undefined {
    return this.locations.get(locationId);
  }

  getAllLocations(): LocationStateData[] {
    return Array.from(this.locations.values());
  }

  updateLocationState(locationId: string, changes: Record<string, any>): void {
    const currentState = this.locations.get(locationId) || {
      locationId,
      state: {},
      visited: false,
      visitCount: 0,
      lastVisited: null
    };

    this.locations.set(locationId, {
      ...currentState,
      state: {
        ...currentState.state,
        ...changes
      }
    });
  }

  visitLocation(locationId: string): void {
    const currentState = this.locations.get(locationId) || {
      locationId,
      state: {},
      visited: false,
      visitCount: 0,
      lastVisited: null
    };

    this.locations.set(locationId, {
      ...currentState,
      visited: true,
      visitCount: currentState.visitCount + 1,
      lastVisited: new Date().toISOString()
    });
  }

  setLocationState(locationId: string, state: LocationStateData): void {
    this.locations.set(locationId, state);
  }
}

