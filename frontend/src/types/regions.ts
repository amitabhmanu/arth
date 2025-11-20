export interface Location {
  id: string;
  name: string;
  description: string;
}

export interface Region {
  id: string;
  name: string;
  description: string;
  philosophy: string;
  mentor_id?: string;
  locations: Location[];
}

export interface LocationStateData {
  locationId: string;
  state: Record<string, any>;
  visited: boolean;
  visitCount: number;
  lastVisited: string | null;
}

export interface VisualChange {
  id: string;
  description: string;
  visualIndicator: string; // e.g., "new_building", "changed_landscape"
  timestamp: string;
}

export interface RegionStateData {
  regionId: string;
  state: Record<string, any>;
  visualChanges: VisualChange[];
  locations: Record<string, LocationStateData>;
  lastUpdated: string;
}

export interface LocationEvent {
  id: string;
  title: string;
  description: string;
}

export interface LocationVisitResponse {
  success: boolean;
  location_id: string;
  visited: boolean;
  visit_count: number;
  attention_points_used?: number;
  triggered_events?: LocationEvent[];
  discoverable_investigations?: Array<{id: string, title: string}>;
  unlocks?: string[];
}

