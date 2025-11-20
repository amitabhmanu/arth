import React from 'react';
import type { MemoryType, SignificanceScore } from '@/types/memories';
import './MemoryFilter.css';

interface MemoryFilterProps {
  filters: {
    memory_type?: MemoryType;
    significance_score?: SignificanceScore;
  };
  onFilterChange: (filters: {
    memory_type?: MemoryType;
    significance_score?: SignificanceScore;
  }) => void;
}

export function MemoryFilter({ filters, onFilterChange }: MemoryFilterProps) {
  const memoryTypes: MemoryType[] = ['dialogue', 'location', 'event', 'reflection', 'achievement', 'creation'];
  const significanceScores: SignificanceScore[] = ['low', 'normal', 'high', 'profound'];

  const handleTypeChange = (type: MemoryType | 'all') => {
    onFilterChange({
      ...filters,
      memory_type: type === 'all' ? undefined : type,
    });
  };

  const handleSignificanceChange = (score: SignificanceScore | 'all') => {
    onFilterChange({
      ...filters,
      significance_score: score === 'all' ? undefined : score,
    });
  };

  return (
    <div className="memory-filter">
      <div className="memory-filter-group">
        <label className="memory-filter-label">Type</label>
        <div className="memory-filter-buttons">
          <button
            className={`memory-filter-button ${!filters.memory_type ? 'active' : ''}`}
            onClick={() => handleTypeChange('all')}
          >
            All
          </button>
          {memoryTypes.map((type) => (
            <button
              key={type}
              className={`memory-filter-button ${filters.memory_type === type ? 'active' : ''}`}
              onClick={() => handleTypeChange(type)}
            >
              {type.charAt(0).toUpperCase() + type.slice(1)}
            </button>
          ))}
        </div>
      </div>

      <div className="memory-filter-group">
        <label className="memory-filter-label">Significance</label>
        <div className="memory-filter-buttons">
          <button
            className={`memory-filter-button ${!filters.significance_score ? 'active' : ''}`}
            onClick={() => handleSignificanceChange('all')}
          >
            All
          </button>
          {significanceScores.map((score) => (
            <button
              key={score}
              className={`memory-filter-button ${filters.significance_score === score ? 'active' : ''}`}
              onClick={() => handleSignificanceChange(score)}
            >
              {score.charAt(0).toUpperCase() + score.slice(1)}
            </button>
          ))}
        </div>
      </div>
    </div>
  );
}

