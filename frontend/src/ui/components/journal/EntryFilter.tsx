import React, { useEffect, useRef } from 'react';
import { Button } from '@/ui/components/common/Button';

interface EntryFilterProps {
  entryType?: string;
  category?: string;
  onEntryTypeChange?: (type: string | undefined) => void;
  onCategoryChange?: (category: string | undefined) => void;
  onClear?: () => void;
}

export function EntryFilter({
  entryType,
  category,
  onEntryTypeChange,
  onCategoryChange,
  onClear
}: EntryFilterProps) {
  const debounceTimerRef = useRef<NodeJS.Timeout | null>(null);

  const debouncedChange = (callback: (value: string | undefined) => void, value: string | undefined) => {
    if (debounceTimerRef.current) {
      clearTimeout(debounceTimerRef.current);
    }
    debounceTimerRef.current = setTimeout(() => {
      callback(value);
    }, 300);
  };

  useEffect(() => {
    return () => {
      if (debounceTimerRef.current) {
        clearTimeout(debounceTimerRef.current);
      }
    };
  }, []);
  const entryTypeTimerRef = useRef<NodeJS.Timeout | null>(null);
  const categoryTimerRef = useRef<NodeJS.Timeout | null>(null);

  const handleEntryTypeChange = (value: string) => {
    if (entryTypeTimerRef.current) {
      clearTimeout(entryTypeTimerRef.current);
    }
    entryTypeTimerRef.current = setTimeout(() => {
      onEntryTypeChange?.(value || undefined);
    }, 300);
  };

  const handleCategoryChange = (value: string) => {
    if (categoryTimerRef.current) {
      clearTimeout(categoryTimerRef.current);
    }
    categoryTimerRef.current = setTimeout(() => {
      onCategoryChange?.(value || undefined);
    }, 300);
  };

  useEffect(() => {
    return () => {
      if (entryTypeTimerRef.current) clearTimeout(entryTypeTimerRef.current);
      if (categoryTimerRef.current) clearTimeout(categoryTimerRef.current);
    };
  }, []);
  const entryTypes = [
    { value: 'auto', label: 'Auto' },
    { value: 'player', label: 'Player' },
    { value: 'reflection', label: 'Reflection' },
    { value: 'synthesis', label: 'Synthesis' }
  ];

  const categories = [
    { value: 'dialogue', label: 'Dialogue' },
    { value: 'choice', label: 'Choice' },
    { value: 'reflection', label: 'Reflection' },
    { value: 'insight', label: 'Insight' },
    { value: 'synthesis', label: 'Synthesis' },
    { value: 'philosophical_investigation', label: 'Philosophical Investigation' }
  ];

  return (
    <div className="flex flex-col sm:flex-row flex-wrap gap-3 sm:gap-4 items-stretch sm:items-center p-4 bg-gray-50 rounded-lg">
      <div className="flex items-center gap-2 flex-1 sm:flex-none">
        <label htmlFor="entry-type-filter" className="text-sm font-medium text-gray-700 whitespace-nowrap">Type:</label>
        <select
          id="entry-type-filter"
          value={entryType || ''}
          onChange={(e) => handleEntryTypeChange(e.target.value)}
          className="px-3 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          aria-label="Filter by entry type"
        >
          <option value="">All</option>
          {entryTypes.map(type => (
            <option key={type.value} value={type.value}>{type.label}</option>
          ))}
        </select>
      </div>

      <div className="flex items-center gap-2 flex-1 sm:flex-none">
        <label htmlFor="entry-category-filter" className="text-sm font-medium text-gray-700 whitespace-nowrap">Category:</label>
        <select
          id="entry-category-filter"
          value={category || ''}
          onChange={(e) => handleCategoryChange(e.target.value)}
          className="px-3 py-1.5 border border-gray-300 rounded text-sm focus:outline-none focus:ring-2 focus:ring-blue-500"
          aria-label="Filter by category"
        >
          <option value="">All</option>
          {categories.map(cat => (
            <option key={cat.value} value={cat.value}>{cat.label}</option>
          ))}
        </select>
      </div>

      {(entryType || category) && onClear && (
        <Button variant="text" onClick={onClear} className="text-sm">
          Clear Filters
        </Button>
      )}
    </div>
  );
}

