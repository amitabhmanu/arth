import { apiClient } from './client';
import type { Region, RegionStateData } from '@/types/regions';

export type RegionStateResponse = {
  id: string;
  session_id: string;
  region_id: string;
  region_state: Record<string, any>;
  visual_changes: Array<{
    id: string;
    description: string;
    visual_indicator: string;
    timestamp: string;
  }>;
  locations?: Record<string, {
    locationId: string;
    state: Record<string, any>;
    visited: boolean;
    visitCount: number;
    lastVisited: string | null;
  }>;
  created_at: string;
  updated_at: string | null;
};

export type TravelRequest = {
  region_id: string;
  location_id?: string;
};

export type TravelResponse = {
  success: boolean;
  new_region_id: string;
  attention_cost: number;
  remaining_points: number;
};

export type CurrentRegionResponse = {
  region_id: string | null;
  region: Region | null;
};

export const regionsApi = {
  async getRegions(): Promise<Region[]> {
    const response = await apiClient.instance.get<Region[]>('/regions');
    return response.data;
  },

  async getRegion(regionId: string): Promise<Region> {
    const response = await apiClient.instance.get<Region>(`/regions/${regionId}`);
    return response.data;
  },

  async getCurrentRegion(sessionId: string): Promise<CurrentRegionResponse> {
    const response = await apiClient.instance.get<CurrentRegionResponse>(
      `/regions/session/${sessionId}/current`
    );
    return response.data;
  },

  async travel(sessionId: string, request: TravelRequest): Promise<TravelResponse> {
    const response = await apiClient.instance.post<TravelResponse>(
      `/regions/session/${sessionId}/travel`,
      request
    );
    return response.data;
  },

  async getRegionState(sessionId: string, regionId: string): Promise<RegionStateData> {
    const response = await apiClient.instance.get<RegionStateResponse>(
      `/regions/session/${sessionId}/region-state/${regionId}`
    );
    
    // Convert locations from backend format to frontend format
    const locations: Record<string, any> = {};
    if (response.data.locations) {
      for (const [locationId, locData] of Object.entries(response.data.locations)) {
        locations[locationId] = {
          locationId: locData.locationId || locationId,
          state: locData.state || {},
          visited: locData.visited || false,
          visitCount: locData.visitCount || 0,
          lastVisited: locData.lastVisited || null
        };
      }
    }
    
    return {
      regionId: response.data.region_id,
      state: response.data.region_state || {},
      visualChanges: (response.data.visual_changes || []).map(vc => ({
        id: vc.id,
        description: vc.description,
        visualIndicator: vc.visual_indicator,
        timestamp: vc.timestamp
      })),
      locations: locations,
      lastUpdated: response.data.updated_at || response.data.created_at
    };
  },

  async getRegionHistory(sessionId: string, regionId: string): Promise<{
    region_id: string;
    visual_changes: Array<{
      id: string;
      description: string;
      visual_indicator: string;
      timestamp: string;
    }>;
    region_state: Record<string, any>;
  }> {
    const response = await apiClient.instance.get(
      `/regions/session/${sessionId}/region-state/${regionId}/history`
    );
    return response.data;
  },

  async visitLocation(sessionId: string, regionId: string, locationId: string): Promise<{
    success: boolean;
    location_id: string;
    visited: boolean;
    visit_count: number;
    attention_points_used?: number;
    triggered_events?: Array<{id: string, title: string, description: string}>;
    discoverable_investigations?: Array<{id: string, title: string}>;
    unlocks?: string[];
  }> {
    const response = await apiClient.instance.post(
      `/regions/session/${sessionId}/region/${regionId}/visit-location/${locationId}`
    );
    return response.data;
  },
};

