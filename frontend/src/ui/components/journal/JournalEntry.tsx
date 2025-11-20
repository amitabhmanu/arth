import React, { memo } from 'react';
import type { JournalEntry as JournalEntryType } from '@/types/journal';

interface JournalEntryProps {
  entry: JournalEntryType;
  onSelect?: (entry: JournalEntryType) => void;
  compact?: boolean;
}

export const JournalEntry = memo(function JournalEntry({ entry, onSelect, compact = false }: JournalEntryProps) {
  const entryTypeColors = {
    auto: 'bg-blue-50 border-blue-200',
    player: 'bg-green-50 border-green-200',
    reflection: 'bg-purple-50 border-purple-200',
    synthesis: 'bg-orange-50 border-orange-200'
  };

  const entryTypeLabels = {
    auto: 'Auto',
    player: 'Player',
    reflection: 'Reflection',
    synthesis: 'Synthesis'
  };

  const handleClick = () => {
    if (onSelect) {
      onSelect(entry);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (onSelect && (e.key === 'Enter' || e.key === ' ')) {
      e.preventDefault();
      onSelect(entry);
    }
  };

  const ariaLabel = `${entry.title}, ${entryTypeLabels[entry.entry_type]} entry, created ${new Date(entry.created_at).toLocaleDateString()}`;

  if (compact) {
        return (
          <div
            className={`p-3 border rounded-lg cursor-pointer hover:shadow-md transition-all duration-200 ease-in-out transform hover:scale-[1.02] focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 ${entryTypeColors[entry.entry_type] || 'bg-gray-50 border-gray-200'}`}
            onClick={handleClick}
            onKeyDown={handleKeyDown}
            role={onSelect ? "button" : "article"}
            tabIndex={onSelect ? 0 : undefined}
            aria-label={ariaLabel}
          >
        <div className="flex items-start justify-between mb-2">
          <h3 className="font-semibold text-gray-900 text-sm">{entry.title}</h3>
          <span className="text-xs px-2 py-1 rounded bg-white text-gray-600">
            {entryTypeLabels[entry.entry_type]}
          </span>
        </div>
        <p className="text-sm text-gray-600 line-clamp-2">{entry.content}</p>
        <div className="flex items-center gap-2 mt-2">
                <span className="text-xs text-gray-600">
                  {new Date(entry.created_at).toLocaleDateString()}
                </span>
          {entry.tags.length > 0 && (
            <div className="flex gap-1 flex-wrap">
              {entry.tags.slice(0, 3).map(tag => (
                <span key={tag} className="text-xs px-1.5 py-0.5 rounded bg-gray-200 text-gray-600">
                  {tag}
                </span>
              ))}
            </div>
          )}
        </div>
      </div>
    );
  }

        return (
          <div
            className={`p-4 border rounded-lg cursor-pointer hover:shadow-md transition-all duration-200 ease-in-out transform hover:scale-[1.01] focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 ${entryTypeColors[entry.entry_type] || 'bg-gray-50 border-gray-200'}`}
            onClick={handleClick}
            onKeyDown={handleKeyDown}
            role={onSelect ? "button" : "article"}
            tabIndex={onSelect ? 0 : undefined}
            aria-label={ariaLabel}
          >
      <div className="flex items-start justify-between mb-3">
        <h3 className="font-semibold text-gray-900 text-lg">{entry.title}</h3>
        <div className="flex items-center gap-2">
          {entry.category && (
            <span className="text-xs px-2 py-1 rounded bg-white text-gray-600">
              {entry.category}
            </span>
          )}
          <span className="text-xs px-2 py-1 rounded bg-white text-gray-600">
            {entryTypeLabels[entry.entry_type]}
          </span>
        </div>
      </div>
      <p className="text-gray-700 mb-3 whitespace-pre-wrap">{entry.content}</p>
      <div className="flex items-center justify-between">
        <div className="flex gap-2 flex-wrap">
          {entry.tags.map(tag => (
            <span key={tag} className="text-xs px-2 py-1 rounded bg-gray-200 text-gray-600">
              {tag}
            </span>
          ))}
        </div>
              <span className="text-sm text-gray-600">
                {new Date(entry.created_at).toLocaleDateString()}
              </span>
      </div>
    </div>
  );
});

