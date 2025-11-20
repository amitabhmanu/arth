import type { JournalEntry, JournalStateData, ReflectionPrompt } from '@/types/journal';

export class JournalManager {
  private state: JournalStateData;

  constructor(initialState?: JournalStateData) {
    this.state = initialState || this.getDefaultState();
  }

  private getDefaultState(): JournalStateData {
    return {
      entries: [],
      lastEntryDate: null,
      totalEntries: 0,
      categories: {}
    };
  }

  getJournalState(): JournalStateData {
    return { ...this.state };
  }

  addEntry(entry: JournalEntry): void {
    this.state.entries.push(entry);
    this.state.totalEntries = this.state.entries.length;
    this.state.lastEntryDate = entry.created_at;
    
    // Update category count
    if (entry.category) {
      this.state.categories[entry.category] = (this.state.categories[entry.category] || 0) + 1;
    }
  }

  getEntries(filters?: {
    entryType?: string;
    category?: string;
    tags?: string[];
    searchQuery?: string;
  }): JournalEntry[] {
    let entries = [...this.state.entries];

    if (filters?.entryType) {
      entries = entries.filter(e => e.entry_type === filters.entryType);
    }

    if (filters?.category) {
      entries = entries.filter(e => e.category === filters.category);
    }

    if (filters?.tags && filters.tags.length > 0) {
      entries = entries.filter(e => 
        filters.tags!.some(tag => e.tags.includes(tag))
      );
    }

    if (filters?.searchQuery) {
      const query = filters.searchQuery.toLowerCase();
      entries = entries.filter(e => 
        e.title.toLowerCase().includes(query) ||
        e.content.toLowerCase().includes(query)
      );
    }

    // Sort by created_at descending
    return entries.sort((a, b) => 
      new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
    );
  }

  getEntry(entryId: string): JournalEntry | null {
    return this.state.entries.find(e => e.id === entryId) || null;
  }

  updateEntry(entryId: string, updates: Partial<JournalEntry>): boolean {
    const entry = this.getEntry(entryId);
    if (!entry) return false;

    // Handle category change
    if (updates.category !== undefined && updates.category !== entry.category) {
      // Decrement old category
      if (entry.category) {
        this.state.categories[entry.category] = Math.max(0, (this.state.categories[entry.category] || 0) - 1);
      }
      // Increment new category
      if (updates.category) {
        this.state.categories[updates.category] = (this.state.categories[updates.category] || 0) + 1;
      }
    }

    Object.assign(entry, updates);
    return true;
  }

  deleteEntry(entryId: string): boolean {
    const index = this.state.entries.findIndex(e => e.id === entryId);
    if (index === -1) return false;

    const entry = this.state.entries[index];
    this.state.entries.splice(index, 1);
    this.state.totalEntries = this.state.entries.length;

    // Update category count
    if (entry.category) {
      this.state.categories[entry.category] = Math.max(0, (this.state.categories[entry.category] || 0) - 1);
    }

    // Update lastEntryDate to the most recent remaining entry
    if (this.state.entries.length > 0) {
      const sortedEntries = [...this.state.entries].sort((a, b) =>
        new Date(b.created_at).getTime() - new Date(a.created_at).getTime()
      );
      this.state.lastEntryDate = sortedEntries[0].created_at;
    } else {
      this.state.lastEntryDate = null;
    }

    return true;
  }

  searchEntries(query: string): JournalEntry[] {
    return this.getEntries({ searchQuery: query });
  }

  getEntriesByCategory(category: string): JournalEntry[] {
    return this.getEntries({ category });
  }

  getEntriesByType(entryType: string): JournalEntry[] {
    return this.getEntries({ entryType });
  }
}

