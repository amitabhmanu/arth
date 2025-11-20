import { describe, it, expect, beforeEach } from 'vitest';
import { JournalManager } from './JournalManager';
import type { JournalEntry } from '@/types/journal';

describe('JournalManager', () => {
  let manager: JournalManager;

  beforeEach(() => {
    manager = new JournalManager();
  });

  describe('Entry Management', () => {
    it('should create a new manager with empty state', () => {
      const state = manager.getJournalState();
      expect(state.entries).toEqual([]);
      expect(state.totalEntries).toBe(0);
      expect(state.lastEntryDate).toBeNull();
      expect(state.categories).toEqual({});
    });

    it('should add a new entry', () => {
      const entry: JournalEntry = {
        id: 'entry-1',
        entry_type: 'player',
        title: 'Test Entry',
        content: 'This is a test entry',
        metadata: {},
        tags: ['test'],
        category: 'general',
        created_at: new Date().toISOString(),
      };

      manager.addEntry(entry);
      const state = manager.getJournalState();

      expect(state.entries).toHaveLength(1);
      expect(state.totalEntries).toBe(1);
      expect(state.entries[0]).toEqual(entry);
      expect(state.lastEntryDate).toBe(entry.created_at);
      expect(state.categories.general).toBe(1);
    });

    it('should update category count when adding entry', () => {
      const entry1: JournalEntry = {
        id: 'entry-1',
        entry_type: 'player',
        title: 'Entry 1',
        content: 'Content 1',
        metadata: {},
        tags: [],
        category: 'dialogue',
        created_at: new Date().toISOString(),
      };

      const entry2: JournalEntry = {
        id: 'entry-2',
        entry_type: 'auto',
        title: 'Entry 2',
        content: 'Content 2',
        metadata: {},
        tags: [],
        category: 'dialogue',
        created_at: new Date().toISOString(),
      };

      manager.addEntry(entry1);
      manager.addEntry(entry2);

      const state = manager.getJournalState();
      expect(state.categories.dialogue).toBe(2);
    });

    it('should handle entries without category', () => {
      const entry: JournalEntry = {
        id: 'entry-1',
        entry_type: 'player',
        title: 'Test Entry',
        content: 'Content',
        metadata: {},
        tags: [],
        category: null,
        created_at: new Date().toISOString(),
      };

      manager.addEntry(entry);
      const state = manager.getJournalState();

      expect(state.categories).toEqual({});
    });
  });

  describe('Entry Retrieval', () => {
    beforeEach(() => {
      const entries: JournalEntry[] = [
        {
          id: 'entry-1',
          entry_type: 'auto',
          title: 'Auto Entry',
          content: 'Auto content',
          metadata: {},
          tags: ['auto'],
          category: 'dialogue',
          created_at: '2025-01-10T10:00:00Z',
        },
        {
          id: 'entry-2',
          entry_type: 'player',
          title: 'Player Entry',
          content: 'Player content',
          metadata: {},
          tags: ['player', 'reflection'],
          category: 'reflection',
          created_at: '2025-01-11T10:00:00Z',
        },
        {
          id: 'entry-3',
          entry_type: 'reflection',
          title: 'Reflection Entry',
          content: 'Reflection content',
          metadata: {},
          tags: ['reflection'],
          category: 'reflection',
          created_at: '2025-01-12T10:00:00Z',
        },
      ];

      entries.forEach(entry => manager.addEntry(entry));
    });

    it('should retrieve all entries sorted by date descending', () => {
      const entries = manager.getEntries();
      
      expect(entries).toHaveLength(3);
      expect(entries[0].id).toBe('entry-3'); // Most recent
      expect(entries[1].id).toBe('entry-2');
      expect(entries[2].id).toBe('entry-1'); // Oldest
    });

    it('should filter entries by type', () => {
      const playerEntries = manager.getEntries({ entryType: 'player' });
      
      expect(playerEntries).toHaveLength(1);
      expect(playerEntries[0].entry_type).toBe('player');
    });

    it('should filter entries by category', () => {
      const reflectionEntries = manager.getEntries({ category: 'reflection' });
      
      expect(reflectionEntries).toHaveLength(2);
      expect(reflectionEntries.every(e => e.category === 'reflection')).toBe(true);
    });

    it('should filter entries by tags', () => {
      const reflectionTagged = manager.getEntries({ tags: ['reflection'] });
      
      expect(reflectionTagged).toHaveLength(2);
      expect(reflectionTagged.every(e => e.tags.includes('reflection'))).toBe(true);
    });

    it('should search entries by title', () => {
      const results = manager.getEntries({ searchQuery: 'Player' });
      
      expect(results).toHaveLength(1);
      expect(results[0].title).toContain('Player');
    });

    it('should search entries by content', () => {
      const results = manager.getEntries({ searchQuery: 'Player content' });
      
      expect(results).toHaveLength(1);
      expect(results[0].content).toContain('Player content');
    });

    it('should combine multiple filters', () => {
      const results = manager.getEntries({
        category: 'reflection',
        tags: ['reflection'],
      });
      
      expect(results).toHaveLength(2);
      expect(results.every(e => e.category === 'reflection' && e.tags.includes('reflection'))).toBe(true);
    });

    it('should return empty array for no matches', () => {
      const results = manager.getEntries({ entryType: 'synthesis' });
      
      expect(results).toEqual([]);
    });
  });

  describe('Entry Retrieval by ID', () => {
    it('should retrieve entry by ID', () => {
      const entry: JournalEntry = {
        id: 'entry-1',
        entry_type: 'player',
        title: 'Test Entry',
        content: 'Content',
        metadata: {},
        tags: [],
        category: null,
        created_at: new Date().toISOString(),
      };

      manager.addEntry(entry);
      const retrieved = manager.getEntry('entry-1');

      expect(retrieved).toEqual(entry);
    });

    it('should return null for non-existent entry', () => {
      const retrieved = manager.getEntry('non-existent');
      expect(retrieved).toBeNull();
    });
  });

  describe('Entry Updates', () => {
    it('should update an existing entry', () => {
      const entry: JournalEntry = {
        id: 'entry-1',
        entry_type: 'player',
        title: 'Original Title',
        content: 'Original Content',
        metadata: {},
        tags: [],
        category: null,
        created_at: new Date().toISOString(),
      };

      manager.addEntry(entry);
      const updated = manager.updateEntry('entry-1', {
        title: 'Updated Title',
        content: 'Updated Content',
      });

      expect(updated).toBe(true);
      const retrieved = manager.getEntry('entry-1');
      expect(retrieved?.title).toBe('Updated Title');
      expect(retrieved?.content).toBe('Updated Content');
    });

    it('should return false for non-existent entry', () => {
      const updated = manager.updateEntry('non-existent', { title: 'New Title' });
      expect(updated).toBe(false);
    });

    it('should update category and update category count', () => {
      const entry: JournalEntry = {
        id: 'entry-1',
        entry_type: 'player',
        title: 'Test',
        content: 'Content',
        metadata: {},
        tags: [],
        category: 'dialogue',
        created_at: new Date().toISOString(),
      };

      manager.addEntry(entry);
      manager.updateEntry('entry-1', { category: 'reflection' });

      const state = manager.getJournalState();
      expect(state.categories.dialogue).toBe(0);
      expect(state.categories.reflection).toBe(1);
    });
  });

  describe('Entry Deletion', () => {
    beforeEach(() => {
      const entry: JournalEntry = {
        id: 'entry-1',
        entry_type: 'player',
        title: 'Test Entry',
        content: 'Content',
        metadata: {},
        tags: [],
        category: 'dialogue',
        created_at: new Date().toISOString(),
      };

      manager.addEntry(entry);
    });

    it('should delete an entry', () => {
      const deleted = manager.deleteEntry('entry-1');
      
      expect(deleted).toBe(true);
      const state = manager.getJournalState();
      expect(state.entries).toHaveLength(0);
      expect(state.totalEntries).toBe(0);
    });

    it('should update category count when deleting entry', () => {
      manager.deleteEntry('entry-1');
      
      const state = manager.getJournalState();
      expect(state.categories.dialogue).toBe(0);
    });

    it('should return false for non-existent entry', () => {
      const deleted = manager.deleteEntry('non-existent');
      expect(deleted).toBe(false);
    });

    it('should not allow category count to go negative', () => {
      manager.deleteEntry('entry-1');
      manager.deleteEntry('entry-1'); // Try to delete again
      
      const state = manager.getJournalState();
      expect(state.categories.dialogue).toBe(0);
    });
  });

  describe('Search Functionality', () => {
    beforeEach(() => {
      const entries: JournalEntry[] = [
        {
          id: 'entry-1',
          entry_type: 'player',
          title: 'Philosophy and Life',
          content: 'I learned about stoicism today',
          metadata: {},
          tags: [],
          category: null,
          created_at: new Date().toISOString(),
        },
        {
          id: 'entry-2',
          entry_type: 'auto',
          title: 'Daily Reflection',
          content: 'Today was interesting',
          metadata: {},
          tags: [],
          category: null,
          created_at: new Date().toISOString(),
        },
      ];

      entries.forEach(entry => manager.addEntry(entry));
    });

    it('should search entries by query', () => {
      const results = manager.searchEntries('stoicism');
      
      expect(results).toHaveLength(1);
      expect(results[0].content).toContain('stoicism');
    });

    it('should be case-insensitive', () => {
      const results = manager.searchEntries('PHILOSOPHY');
      
      expect(results).toHaveLength(1);
      expect(results[0].title).toContain('Philosophy');
    });

    it('should return empty array for no matches', () => {
      const results = manager.searchEntries('nonexistent');
      expect(results).toEqual([]);
    });
  });

  describe('Category Filtering', () => {
    beforeEach(() => {
      const entries: JournalEntry[] = [
        {
          id: 'entry-1',
          entry_type: 'player',
          title: 'Entry 1',
          content: 'Content 1',
          metadata: {},
          tags: [],
          category: 'dialogue',
          created_at: new Date().toISOString(),
        },
        {
          id: 'entry-2',
          entry_type: 'auto',
          title: 'Entry 2',
          content: 'Content 2',
          metadata: {},
          tags: [],
          category: 'choice',
          created_at: new Date().toISOString(),
        },
      ];

      entries.forEach(entry => manager.addEntry(entry));
    });

    it('should filter entries by category', () => {
      const dialogueEntries = manager.getEntriesByCategory('dialogue');
      
      expect(dialogueEntries).toHaveLength(1);
      expect(dialogueEntries[0].category).toBe('dialogue');
    });

    it('should return empty array for non-existent category', () => {
      const results = manager.getEntriesByCategory('nonexistent');
      expect(results).toEqual([]);
    });
  });

  describe('Type Filtering', () => {
    beforeEach(() => {
      const entries: JournalEntry[] = [
        {
          id: 'entry-1',
          entry_type: 'auto',
          title: 'Auto Entry',
          content: 'Content',
          metadata: {},
          tags: [],
          category: null,
          created_at: new Date().toISOString(),
        },
        {
          id: 'entry-2',
          entry_type: 'player',
          title: 'Player Entry',
          content: 'Content',
          metadata: {},
          tags: [],
          category: null,
          created_at: new Date().toISOString(),
        },
      ];

      entries.forEach(entry => manager.addEntry(entry));
    });

    it('should filter entries by type', () => {
      const autoEntries = manager.getEntriesByType('auto');
      
      expect(autoEntries).toHaveLength(1);
      expect(autoEntries[0].entry_type).toBe('auto');
    });

    it('should return empty array for non-existent type', () => {
      const results = manager.getEntriesByType('synthesis');
      expect(results).toEqual([]);
    });
  });

  describe('State Management', () => {
    it('should maintain correct state after multiple operations', () => {
      const entry1: JournalEntry = {
        id: 'entry-1',
        entry_type: 'player',
        title: 'Entry 1',
        content: 'Content 1',
        metadata: {},
        tags: [],
        category: 'dialogue',
        created_at: '2025-01-10T10:00:00Z',
      };

      const entry2: JournalEntry = {
        id: 'entry-2',
        entry_type: 'auto',
        title: 'Entry 2',
        content: 'Content 2',
        metadata: {},
        tags: [],
        category: 'dialogue',
        created_at: '2025-01-11T10:00:00Z',
      };

      manager.addEntry(entry1);
      manager.addEntry(entry2);
      manager.updateEntry('entry-1', { category: 'reflection' });
      manager.deleteEntry('entry-2');

      const state = manager.getJournalState();
      expect(state.totalEntries).toBe(1);
      expect(state.categories.dialogue).toBe(0);
      expect(state.categories.reflection).toBe(1);
      expect(state.lastEntryDate).toBe(entry1.created_at);
    });
  });
});

