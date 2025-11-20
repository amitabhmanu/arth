import { create } from 'zustand';
import type { Insight, InsightStateData } from '@/types/insights';
import * as insightsApi from '@/services/api/insights';
import { useToastStore } from '@/store/toastStore';

interface InsightsStore {
  insights: Insight[];
  unviewedCount: number;
  isLoading: boolean;
  error: string | null;
  cache: Map<string, { insights: Insight[]; unviewedCount: number; timestamp: number }>;

  loadInsights: (sessionId: string, filters?: any, forceRefresh?: boolean) => Promise<void>;
  generateInsights: (sessionId: string, types?: string[]) => Promise<void>;
  markViewed: (sessionId: string, insightId: string) => Promise<void>;
  getInsightState: () => InsightStateData;
  reset: () => void;
}

const CACHE_TTL = 5 * 60 * 1000; // 5 minutes

export const useInsightsStore = create<InsightsStore>((set, get) => ({
  insights: [],
  unviewedCount: 0,
  isLoading: false,
  error: null,
  cache: new Map(),

  loadInsights: async (sessionId: string, filters?: any, forceRefresh: boolean = false) => {
    const { cache } = get();
    const cached = cache.get(sessionId);
    
    // Check cache if not forcing refresh
    if (!forceRefresh && cached && Date.now() - cached.timestamp < CACHE_TTL) {
      set({
        insights: cached.insights,
        unviewedCount: cached.unviewedCount,
        isLoading: false,
      });
      return;
    }
    
    set({ isLoading: true, error: null });
    try {
      const response = await insightsApi.insightsApi.getInsights(sessionId, filters);
      
      // Update cache
      cache.set(sessionId, {
        insights: response.insights,
        unviewedCount: response.unviewed_count,
        timestamp: Date.now(),
      });
      
      set({
        insights: response.insights,
        unviewedCount: response.unviewed_count,
        isLoading: false,
        cache,
      });
    } catch (error: any) {
      set({
        error: error.message || 'Failed to load insights',
        isLoading: false,
      });
      throw error;
    }
  },

  generateInsights: async (sessionId: string, types?: string[]) => {
    set({ isLoading: true, error: null });
    try {
      const response = await insightsApi.insightsApi.generateInsights(sessionId, {
        insight_types: types
      });
      const { insights: currentInsights, cache } = get();
      const updatedInsights = [...currentInsights, ...response.insights];
      
      // Update cache
      if (cache.has(sessionId)) {
        cache.set(sessionId, {
          insights: updatedInsights,
          unviewedCount: response.insights.filter(i => !i.viewed_at).length,
          timestamp: Date.now(),
        });
      }
      
      set({
        insights: updatedInsights,
        isLoading: false,
        cache,
      });
      useToastStore.getState().showToast(
        `Generated ${response.insights_generated} new insight${response.insights_generated !== 1 ? 's' : ''}`,
        'success'
      );
    } catch (error: any) {
      set({
        error: error.message || 'Failed to generate insights',
        isLoading: false,
      });
      useToastStore.getState().showToast('Failed to generate insights', 'error');
      throw error;
    }
  },

  markViewed: async (sessionId: string, insightId: string) => {
    // Optimistic update: mark as viewed immediately
    const { insights, unviewedCount, cache } = get();
    const originalInsight = insights.find(i => i.id === insightId);
    const wasUnviewed = !originalInsight?.viewed_at;
    
    const optimisticInsights = insights.map(insight =>
      insight.id === insightId ? { ...insight, viewed_at: new Date().toISOString() } : insight
    );
    set({
      insights: optimisticInsights,
      unviewedCount: wasUnviewed ? Math.max(0, unviewedCount - 1) : unviewedCount,
    });
    
    // Update cache
    if (cache.has(sessionId)) {
      cache.set(sessionId, {
        insights: optimisticInsights,
        unviewedCount: wasUnviewed ? Math.max(0, unviewedCount - 1) : unviewedCount,
        timestamp: cache.get(sessionId)!.timestamp,
      });
      set({ cache });
    }
    
    try {
      await insightsApi.insightsApi.markViewed(sessionId, insightId);
      // No need to update again, optimistic update is already applied
    } catch (error: any) {
      // Rollback optimistic update
      if (originalInsight) {
        const rolledBackInsights = insights.map(insight =>
          insight.id === insightId ? originalInsight : insight
        );
        set({
          insights: rolledBackInsights,
          unviewedCount: wasUnviewed ? unviewedCount + 1 : unviewedCount,
        });
        
        // Update cache
        if (cache.has(sessionId)) {
          cache.set(sessionId, {
            insights: rolledBackInsights,
            unviewedCount: wasUnviewed ? unviewedCount + 1 : unviewedCount,
            timestamp: cache.get(sessionId)!.timestamp,
          });
          set({ cache });
        }
      }
      set({
        error: error.message || 'Failed to mark insight viewed',
      });
      throw error;
    }
  },

  getInsightState: () => {
    const { insights, unviewedCount } = get();
    return {
      insights,
      lastGenerated: insights.length > 0 ? insights[0].generated_at : null,
      unviewedCount
    };
  },

  reset: () => {
    set({
      insights: [],
      unviewedCount: 0,
      isLoading: false,
      error: null,
      cache: new Map(),
    });
  },
}));

