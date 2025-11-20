import React from 'react';
import type { MemoryStats as MemoryStatsType } from '@/types/memories';
import './MemoryStats.css';

interface MemoryStatsProps {
  stats: MemoryStatsType;
}

export function MemoryStats({ stats }: MemoryStatsProps) {
  return (
    <div className="memory-stats">
      <div className="memory-stats-header">
        <h2 className="memory-stats-title">Memory Collection</h2>
        <div className="memory-stats-total">
          <span className="memory-stats-number">{stats.total_memories}</span>
          <span className="memory-stats-label">Total Memories</span>
        </div>
      </div>

      {Object.keys(stats.by_type).length > 0 && (
        <div className="memory-stats-section">
          <h3 className="memory-stats-section-title">By Type</h3>
          <div className="memory-stats-grid">
            {Object.entries(stats.by_type).map(([type, count]) => (
              <div key={type} className="memory-stats-item">
                <span className="memory-stats-item-label">{type.charAt(0).toUpperCase() + type.slice(1)}</span>
                <span className="memory-stats-item-value">{count}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {Object.keys(stats.by_significance).length > 0 && (
        <div className="memory-stats-section">
          <h3 className="memory-stats-section-title">By Significance</h3>
          <div className="memory-stats-grid">
            {Object.entries(stats.by_significance).map(([score, count]) => (
              <div key={score} className="memory-stats-item">
                <span className="memory-stats-item-label">{score.charAt(0).toUpperCase() + score.slice(1)}</span>
                <span className="memory-stats-item-value">{count}</span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

