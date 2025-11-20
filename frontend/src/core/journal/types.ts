export type JournalEntryData = {
  id: string;
  entryType: 'auto' | 'player' | 'reflection' | 'synthesis';
  title: string;
  content: string;
  metadata: Record<string, any>;
  tags: string[];
  category: string | null;
  createdAt: string;
};

export type JournalStateData = {
  entries: JournalEntryData[];
  lastEntryDate: string | null;
  totalEntries: number;
  categories: Record<string, number>;
};

