import React from 'react';
import type { LegacyItem } from '@/services/api/legacy';
import { ProgressBar } from '@/ui/components/common/ProgressBar';
import './LegacyItemCard.css';

interface LegacyItemCardProps {
  legacy: LegacyItem;
  onView?: () => void;
  onMutate?: () => void;
}

export function LegacyItemCard({ legacy, onView, onMutate }: LegacyItemCardProps) {
  const persistencePercent = legacy.persistence_score * 100;
  const mutationsCount = legacy.mutation_history?.length || 0;

  return (
    <div className="legacy-item-card">
      <div className="legacy-item-header">
        <h3 className="legacy-item-title">{legacy.title}</h3>
        <span className="legacy-item-type">{legacy.legacy_type}</span>
      </div>
      
      <p className="legacy-item-description">{legacy.description}</p>
      
      <div className="legacy-item-persistence">
        <div className="legacy-item-persistence-label">
          <span>Persistence</span>
          <span className="legacy-item-persistence-value">
            {persistencePercent.toFixed(0)}%
          </span>
        </div>
        <ProgressBar 
          progress={persistencePercent}
          showPercentage={false}
        />
      </div>
      
      {mutationsCount > 0 && (
        <div className="legacy-item-mutations">
          <span className="legacy-item-mutations-label">
            Mutations: {mutationsCount}
          </span>
        </div>
      )}
      
      <div className="legacy-item-actions">
        {onView && (
          <button 
            className="legacy-item-action-button"
            onClick={onView}
          >
            View Details
          </button>
        )}
        {onMutate && (
          <button 
            className="legacy-item-action-button"
            onClick={onMutate}
          >
            Simulate Mutation
          </button>
        )}
      </div>
    </div>
  );
}

