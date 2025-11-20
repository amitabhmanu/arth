import React, { useState, useEffect, useRef } from 'react';
import { Input } from '@/ui/components/common/Input';

interface EntrySearchProps {
  onSearch: (query: string) => void;
  placeholder?: string;
}

export function EntrySearch({ onSearch, placeholder = "Search entries..." }: EntrySearchProps) {
  const [query, setQuery] = useState('');
  const debounceTimerRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    // Clear previous timer
    if (debounceTimerRef.current) {
      clearTimeout(debounceTimerRef.current);
    }

    // Set new timer
    debounceTimerRef.current = setTimeout(() => {
      onSearch(query);
    }, 300); // 300ms debounce

    // Cleanup on unmount
    return () => {
      if (debounceTimerRef.current) {
        clearTimeout(debounceTimerRef.current);
      }
    };
  }, [query, onSearch]);

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value;
    setQuery(value);
    // Don't call onSearch immediately - let debounce handle it
  };

  return (
    <div className="mb-4">
      <label htmlFor="journal-search" className="sr-only">
        Search journal entries
      </label>
            <Input
              id="journal-search"
              type="search"
              value={query}
              onChange={handleChange}
              placeholder={placeholder}
              className="w-full focus:ring-2 focus:ring-blue-500 focus:border-blue-500 transition-all duration-150"
              aria-label="Search journal entries"
              aria-describedby="search-help"
            />
      <p id="search-help" className="sr-only">Type to search through your journal entries by title or content</p>
    </div>
  );
}

