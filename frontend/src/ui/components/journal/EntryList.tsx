import React, { useMemo, useState, useEffect } from 'react';
import { JournalEntry } from './JournalEntry';
import { JournalEntrySkeleton } from './JournalEntrySkeleton';
import type { JournalEntry as JournalEntryType } from '@/types/journal';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';

// Dynamic import for react-window to avoid build-time errors
let FixedSizeListComponent: any = null;

interface EntryListProps {
  entries: JournalEntryType[];
  onEntrySelect?: (entry: JournalEntryType) => void;
  isLoading?: boolean;
  compact?: boolean;
  height?: number; // Height of the virtualized list container
}

// Threshold for when to use virtual scrolling (50+ entries)
const VIRTUAL_SCROLL_THRESHOLD = 50;

// Estimated height of each entry (compact vs full)
const ENTRY_HEIGHT_COMPACT = 120;
const ENTRY_HEIGHT_FULL = 180;
const ENTRY_SPACING = 16; // space-y-4 = 16px

interface RowProps {
  index: number;
  style: React.CSSProperties;
  data: {
    entries: JournalEntryType[];
    onEntrySelect?: (entry: JournalEntryType) => void;
    compact: boolean;
  };
}

const Row: React.FC<RowProps> = ({ index, style, data }) => {
  const { entries, onEntrySelect, compact } = data;
  const entry = entries[index];

  if (!entry) return null;

  return (
    <div style={{ ...style, paddingBottom: ENTRY_SPACING }} role="listitem">
      <JournalEntry
        entry={entry}
        onSelect={onEntrySelect}
        compact={compact}
      />
    </div>
  );
};

export function EntryList({ 
  entries, 
  onEntrySelect, 
  isLoading = false, 
  compact = false,
  height = 600 // Default height
}: EntryListProps) {
  const [hasReactWindow, setHasReactWindow] = useState(false);

  // Try to load react-window dynamically
  useEffect(() => {
    if (FixedSizeListComponent === null) {
      import('react-window')
        .then((module) => {
          FixedSizeListComponent = module.FixedSizeList;
          setHasReactWindow(true);
        })
        .catch((err) => {
          console.warn('react-window not available, using fallback rendering:', err);
          setHasReactWindow(false);
        });
    } else if (FixedSizeListComponent) {
      setHasReactWindow(true);
    }
  }, []);

  const shouldUseVirtualScrolling = useMemo(() => {
    return entries.length >= VIRTUAL_SCROLL_THRESHOLD && hasReactWindow;
  }, [entries.length, hasReactWindow]);

  const itemHeight = useMemo(() => {
    return (compact ? ENTRY_HEIGHT_COMPACT : ENTRY_HEIGHT_FULL) + ENTRY_SPACING;
  }, [compact]);

  if (isLoading) {
    return (
      <div className="space-y-4" role="status" aria-live="polite" aria-label="Loading journal entries">
        {[1, 2, 3, 4, 5].map((i) => (
          <JournalEntrySkeleton key={i} compact={compact} />
        ))}
      </div>
    );
  }

  if (entries.length === 0) {
    return (
      <div className="text-center py-12" role="status" aria-live="polite">
        <div className="max-w-2xl mx-auto">
          <div className="text-6xl mb-4" aria-hidden="true">📔</div>
          <h3 className="text-xl font-semibold text-gray-900 mb-2">No journal entries yet</h3>
          <p className="text-gray-600 mb-4">
            Your reflections and experiences will appear here. Start by creating your first entry or continue your journey to generate automatic entries.
          </p>
          <div className="bg-amber-50 border border-amber-200 rounded-lg p-4 max-w-2xl mx-auto text-left">
            <h4 className="font-semibold text-amber-900 mb-2 flex items-center gap-2">
              <span>💡</span> How journal entries are created:
            </h4>
            <ul className="list-disc list-inside space-y-2 text-sm text-amber-800">
              <li><strong>Manual entries:</strong> Click the <strong>"New Entry"</strong> button in the header to write your own reflections</li>
              <li><strong>Automatic entries:</strong> Generated when you discover investigations, complete questlines, or make significant choices</li>
              <li><strong>Dialogue entries:</strong> Created when you have meaningful conversations with mentors</li>
              <li><strong>Reflection prompts:</strong> Appear when you engage with synthesis crises or philosophical challenges</li>
              <li>Journal entries help you track your philosophical journey and reflect on your choices</li>
            </ul>
          </div>
        </div>
      </div>
    );
  }

  // Use virtual scrolling for large lists (only if react-window is available)
  if (shouldUseVirtualScrolling && FixedSizeListComponent) {
    const List = FixedSizeListComponent;
    return (
      <div 
        role="list" 
        aria-label={`Journal entries list (${entries.length} entries)`}
        aria-live="polite" 
        aria-atomic="false"
        className="virtualized-list"
      >
        <List
          height={height}
          itemCount={entries.length}
          itemSize={itemHeight}
          itemData={{
            entries,
            onEntrySelect,
            compact
          }}
          width="100%"
          overscanCount={5} // Render 5 extra items outside visible area for smooth scrolling
        >
          {Row}
        </List>
      </div>
    );
  }

  // Use regular rendering for smaller lists
  return (
    <div className="space-y-4" role="list" aria-label="Journal entries list" aria-live="polite" aria-atomic="false">
      {entries.map(entry => (
        <div key={entry.id} role="listitem">
          <JournalEntry
            entry={entry}
            onSelect={onEntrySelect}
            compact={compact}
          />
        </div>
      ))}
    </div>
  );
}

