import { create } from 'zustand';
import { RegionManager } from '@/core/regions/RegionManager';
import type { Region, RegionStateData } from '@/types/regions';
import { regionsApi } from '@/services/api/regions';

interface RegionStore {
  manager: RegionManager | null;
  currentRegionId: string | null;
  regions: Region[];
  isLoading: boolean;
  error: string | null;
  regionStateUpdateCounter: number; // Counter to trigger re-renders when region state is updated

  loadRegions: (sessionId: string) => Promise<void>;
  setCurrentRegion: (regionId: string | null) => void;
  travelToRegion: (sessionId: string, regionId: string, locationId?: string) => Promise<void>;
  visitLocation: (sessionId: string, regionId: string, locationId: string) => Promise<{
    success: boolean;
    location_id: string;
    visited: boolean;
    visit_count: number;
    attention_points_used?: number;
    triggered_events?: Array<{id: string, title: string, description: string}>;
    discoverable_investigations?: Array<{id: string, title: string}>;
    unlocks?: string[];
  }>;
  loadRegionState: (sessionId: string, regionId: string) => Promise<void>;
  setManager: (manager: RegionManager) => void;
  clearRegions: () => void;
}

export const useRegionStore = create<RegionStore>((set, get) => ({
  manager: null,
  currentRegionId: null,
  regions: [],
  isLoading: false,
  error: null,
  regionStateUpdateCounter: 0,

  setManager: (manager) => {
    set({ manager, error: null });
  },

  loadRegions: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const regions = await regionsApi.getRegions();
      const manager = new RegionManager();
      manager.setRegions(regions);
      
      // Load current region
      const currentRegion = await regionsApi.getCurrentRegion(sessionId);
      
      set({
        manager,
        regions,
        currentRegionId: currentRegion.region_id || null,
        isLoading: false,
        error: null
      });
    } catch (error: any) {
      set({
        isLoading: false,
        error: error.message || 'Failed to load regions'
      });
    }
  },

  setCurrentRegion: (regionId) => {
    set({ currentRegionId: regionId });
  },

  travelToRegion: async (sessionId: string, regionId: string, locationId?: string) => {
    set({ isLoading: true, error: null });
    try {
      const result = await regionsApi.travel(sessionId, {
        region_id: regionId,
        location_id: locationId
      });
      
      if (result.success) {
        const manager = get().manager;
        if (manager) {
          if (locationId) {
            manager.visitLocation(regionId, locationId);
          }
        }
        
        set({
          currentRegionId: result.new_region_id,
          isLoading: false,
          error: null
        });
      } else {
        throw new Error('Travel failed');
      }
    } catch (error: any) {
      set({
        isLoading: false,
        error: error.message || 'Failed to travel to region'
      });
      throw error;
    }
  },

  visitLocation: async (sessionId: string, regionId: string, locationId: string) => {
    set({ isLoading: true, error: null });
    try {
      const result = await regionsApi.visitLocation(sessionId, regionId, locationId);
      
      if (result.success) {
        const manager = get().manager;
        if (manager) {
          manager.visitLocation(regionId, locationId);
        }
        
        // Reload region state to get updated visit counts
        await get().loadRegionState(sessionId, regionId);
        
        set({
          isLoading: false,
          error: null
        });
        
        // Return the result so the caller can access response data
        return result;
      } else {
        throw new Error('Visit location failed');
      }
    } catch (error: any) {
      // Handle both APIError structure (from interceptor) and Axios error structure
      const errorMessage = error.message || error.response?.data?.detail || 'Failed to visit location';
      set({
        isLoading: false,
        error: errorMessage
      });
      // Re-throw with more context, preserving status if available
      const enhancedError = new Error(errorMessage);
      (enhancedError as any).originalError = error;
      (enhancedError as any).status = error.status || error.response?.status;
      throw enhancedError;
    }
  },

  loadRegionState: async (sessionId: string, regionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const regionState = await regionsApi.getRegionState(sessionId, regionId);
      const manager = get().manager;
      if (manager) {
        manager.setRegionState(regionId, regionState);
      }
      // Increment counter to trigger re-render of components using region state
      set({ 
        isLoading: false, 
        error: null,
        regionStateUpdateCounter: get().regionStateUpdateCounter + 1
      });
    } catch (error: any) {
      set({
        isLoading: false,
        error: error.message || 'Failed to load region state'
      });
    }
  },

  clearRegions: () => {
    set({ manager: null, currentRegionId: null, regions: [], error: null, regionStateUpdateCounter: 0 });
  },
}));

