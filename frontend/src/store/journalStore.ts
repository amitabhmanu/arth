import { create } from 'zustand';
import { JournalManager } from '@/core/journal/JournalManager';
import type { JournalEntry, ReflectionPrompt, JournalStateData } from '@/types/journal';
import * as journalApi from '@/services/api/journal';
import { useToastStore } from '@/store/toastStore';

interface JournalStore {
  manager: JournalManager | null;
  isLoading: boolean;
  error: string | null;
  cache: {
    entries: Map<string, { data: JournalEntry[]; timestamp: number; filters?: any }>;
    prompts: Map<string, { data: ReflectionPrompt[]; timestamp: number }>;
  };

  loadEntries: (sessionId: string, filters?: any, forceRefresh?: boolean) => Promise<void>;
  createEntry: (sessionId: string, entry: journalApi.CreateEntryRequest) => Promise<JournalEntry>;
  updateEntry: (sessionId: string, entryId: string, updates: journalApi.UpdateEntryRequest) => Promise<JournalEntry>;
  deleteEntry: (sessionId: string, entryId: string) => Promise<void>;
  generateAutoEntry: (sessionId: string, request: journalApi.GenerateAutoEntryRequest) => Promise<JournalEntry>;
  getReflectionPrompts: (sessionId: string, filters?: any, forceRefresh?: boolean) => Promise<ReflectionPrompt[]>;
  createReflectionPrompt: (sessionId: string, request: journalApi.CreateReflectionPromptRequest) => Promise<ReflectionPrompt>;
  answerReflectionPrompt: (sessionId: string, promptId: string, response: string) => Promise<ReflectionPrompt>;
  getJournalState: () => JournalStateData | null;
  reset: () => void;
}

const CACHE_TTL = 5 * 60 * 1000; // 5 minutes

export const useJournalStore = create<JournalStore>((set, get) => ({
  manager: null,
  isLoading: false,
  error: null,
  cache: {
    entries: new Map(),
    prompts: new Map(),
  },

  loadEntries: async (sessionId: string, filters?: any, forceRefresh: boolean = false) => {
    const cacheKey = `${sessionId}-${JSON.stringify(filters || {})}`;
    const { cache } = get();
    const cached = cache.entries.get(cacheKey);
    
    // Check cache if not forcing refresh
    if (!forceRefresh && cached && Date.now() - cached.timestamp < CACHE_TTL) {
      const manager = new JournalManager({
        entries: cached.data,
        lastEntryDate: cached.data[0]?.created_at || null,
        totalEntries: cached.data.length,
        categories: {}
      });
      set({ manager, isLoading: false });
      return;
    }
    
    set({ isLoading: true, error: null });
    try {
      const response = await journalApi.journalApi.getEntries(sessionId, filters);
      const manager = new JournalManager({
        entries: response.entries,
        lastEntryDate: response.entries[0]?.created_at || null,
        totalEntries: response.total,
        categories: {}
      });
      
      // Update cache
      cache.entries.set(cacheKey, {
        data: response.entries,
        timestamp: Date.now(),
        filters,
      });
      
      set({
        manager,
        isLoading: false,
        cache,
      });
    } catch (error: any) {
      set({
        error: error.message || 'Failed to load journal entries',
        isLoading: false,
      });
      throw error;
    }
  },

  createEntry: async (sessionId: string, entry: journalApi.CreateEntryRequest) => {
    // Optimistic update: create temporary entry
    const tempId = `temp-${Date.now()}`;
    const optimisticEntry: JournalEntry = {
      id: tempId,
      ...entry,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
    };
    
    const { manager } = get();
    if (manager) {
      manager.addEntry(optimisticEntry);
      set({ manager });
    }
    
    try {
      const created = await journalApi.journalApi.createEntry(sessionId, entry);
      const { manager: currentManager, cache } = get();
      if (currentManager) {
        // Remove optimistic entry and add real one
        currentManager.deleteEntry(tempId);
        currentManager.addEntry(created);
        set({ manager: currentManager });
      }
      
      // Invalidate cache for this session
      const cacheKeysToDelete: string[] = [];
      cache.entries.forEach((_, key) => {
        if (key.startsWith(`${sessionId}-`)) {
          cacheKeysToDelete.push(key);
        }
      });
      cacheKeysToDelete.forEach(key => cache.entries.delete(key));
      set({ cache });
      
      useToastStore.getState().showToast('Journal entry created successfully', 'success');
      return created;
    } catch (error: any) {
      // Rollback optimistic update
      const { manager: currentManager } = get();
      if (currentManager) {
        currentManager.deleteEntry(tempId);
        set({ manager: currentManager });
      }
      set({
        error: error.message || 'Failed to create entry',
      });
      useToastStore.getState().showToast('Failed to create journal entry', 'error');
      throw error;
    }
  },

  updateEntry: async (sessionId: string, entryId: string, updates: journalApi.UpdateEntryRequest) => {
    // Optimistic update: save original entry for rollback
    const { manager } = get();
    const originalEntry = manager?.getEntry(entryId);
    
    if (manager && originalEntry) {
      // Apply optimistic update
      const optimisticUpdate = { ...originalEntry, ...updates, updated_at: new Date().toISOString() };
      manager.updateEntry(entryId, optimisticUpdate);
      set({ manager });
    }
    
    try {
      const updated = await journalApi.journalApi.updateEntry(sessionId, entryId, updates);
      const { manager: currentManager, cache } = get();
      if (currentManager) {
        // Replace with server response
        currentManager.updateEntry(entryId, updated);
        set({ manager: currentManager });
      }
      
      // Invalidate cache for this session
      const cacheKeysToDelete: string[] = [];
      cache.entries.forEach((_, key) => {
        if (key.startsWith(`${sessionId}-`)) {
          cacheKeysToDelete.push(key);
        }
      });
      cacheKeysToDelete.forEach(key => cache.entries.delete(key));
      set({ cache });
      
      return updated;
    } catch (error: any) {
      // Rollback optimistic update
      if (manager && originalEntry) {
        manager.updateEntry(entryId, originalEntry);
        set({ manager });
      }
      set({
        error: error.message || 'Failed to update entry',
      });
      throw error;
    }
  },

  deleteEntry: async (sessionId: string, entryId: string) => {
    // Optimistic update: save original entry for rollback
    const { manager } = get();
    const originalEntry = manager?.getEntry(entryId);
    
    if (manager && originalEntry) {
      // Optimistically remove entry
      manager.deleteEntry(entryId);
      set({ manager });
    }
    
    try {
      await journalApi.journalApi.deleteEntry(sessionId, entryId);
      const { cache } = get();
      
      // Invalidate cache for this session
      const cacheKeysToDelete: string[] = [];
      cache.entries.forEach((_, key) => {
        if (key.startsWith(`${sessionId}-`)) {
          cacheKeysToDelete.push(key);
        }
      });
      cacheKeysToDelete.forEach(key => cache.entries.delete(key));
      set({ cache });
    } catch (error: any) {
      // Rollback optimistic update
      if (manager && originalEntry) {
        manager.addEntry(originalEntry);
        set({ manager });
      }
      set({
        error: error.message || 'Failed to delete entry',
      });
      throw error;
    }
  },

  generateAutoEntry: async (sessionId: string, request: journalApi.GenerateAutoEntryRequest) => {
    try {
      const entry = await journalApi.journalApi.generateAutoEntry(sessionId, request);
      const { manager } = get();
      if (manager) {
        manager.addEntry(entry);
        set({ manager });
      }
      return entry;
    } catch (error: any) {
      set({
        error: error.message || 'Failed to generate auto entry',
      });
      throw error;
    }
  },

  getReflectionPrompts: async (sessionId: string, filters?: any, forceRefresh: boolean = false) => {
    const cacheKey = `${sessionId}-${JSON.stringify(filters || {})}`;
    const { cache } = get();
    const cached = cache.prompts.get(cacheKey);
    
    // Check cache if not forcing refresh
    if (!forceRefresh && cached && Date.now() - cached.timestamp < CACHE_TTL) {
      return cached.data;
    }
    
    try {
      const response = await journalApi.journalApi.getReflectionPrompts(sessionId, filters);
      
      // Update cache
      cache.prompts.set(cacheKey, {
        data: response.prompts,
        timestamp: Date.now(),
      });
      
      set({ cache });
      return response.prompts;
    } catch (error: any) {
      set({
        error: error.message || 'Failed to get reflection prompts',
      });
      throw error;
    }
  },

  createReflectionPrompt: async (sessionId: string, request: journalApi.CreateReflectionPromptRequest) => {
    try {
      return await journalApi.journalApi.createReflectionPrompt(sessionId, request);
    } catch (error: any) {
      set({
        error: error.message || 'Failed to create reflection prompt',
      });
      throw error;
    }
  },

  answerReflectionPrompt: async (sessionId: string, promptId: string, response: string) => {
    try {
      return await journalApi.journalApi.answerReflectionPrompt(sessionId, promptId, {
        player_response: response
      });
    } catch (error: any) {
      set({
        error: error.message || 'Failed to answer reflection prompt',
      });
      throw error;
    }
  },

  getJournalState: () => {
    const { manager } = get();
    return manager?.getJournalState() || null;
  },

  reset: () => {
    set({
      manager: null,
      isLoading: false,
      error: null,
      cache: { entries: new Map(), prompts: new Map() },
    });
  },
}));

