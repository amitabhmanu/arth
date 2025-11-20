import React from 'react';
import { useLensStore } from '@/store/lensStore';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import './LensSelector.css';

interface LensSelectorProps {
  sessionId: string;
  onLensChange?: (lens: string) => void;
}

export function LensSelector({ sessionId, onLensChange }: LensSelectorProps) {
  const {
    availableLenses,
    activeLens,
    lensInfo,
    isLoading,
    setActiveLens: setLens,
  } = useLensStore();
  
  // Note: loadAvailableLenses and loadActiveLens are called by LensScreen
  // to avoid duplicate calls and infinite loops

  const handleLensChange = async (lens: string) => {
    if (lens === activeLens) {
      return;
    }
    
    if (isLoading) {
      return;
    }
    
    try {
      await setLens(sessionId, lens);
      if (onLensChange) {
        onLensChange(lens);
      }
    } catch (error) {
      console.error('Failed to change lens:', error);
      alert(`Failed to change lens: ${error instanceof Error ? error.message : 'Unknown error'}`);
    }
  };

  if (isLoading && availableLenses.length === 0) {
    return (
      <div className="lens-selector">
        <LoadingSpinner size="small" />
      </div>
    );
  }

  return (
    <div className="lens-selector" role="toolbar" aria-label="Philosophical lens selector">
      <div className="lens-selector-header">
        <h3 className="lens-selector-title">View Through</h3>
        {lensInfo && (
          <div 
            className="lens-selector-active"
            style={{ borderColor: lensInfo.color }}
          >
            <span className="lens-selector-active-name">{lensInfo.name}</span>
            <span className="lens-selector-active-description">{lensInfo.description}</span>
          </div>
        )}
      </div>
      
      <div className="lens-selector-grid" role="radiogroup" aria-label="Available lenses">
        {availableLenses.map((lens) => (
          <button
            key={lens.lens}
            className={`lens-selector-option ${activeLens === lens.lens ? 'active' : ''}`}
            role="radio"
            aria-checked={activeLens === lens.lens}
            onClick={(e) => {
              e.preventDefault();
              e.stopPropagation();
              handleLensChange(lens.lens);
            }}
            onKeyDown={(e) => {
              if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                handleLensChange(lens.lens);
              }
            }}
            style={{
              borderColor: activeLens === lens.lens ? lens.color : 'transparent',
              backgroundColor: activeLens === lens.lens ? `${lens.color}20` : 'transparent',
            }}
            disabled={isLoading}
            type="button"
          >
            <div 
              className="lens-selector-option-color"
              style={{ backgroundColor: lens.color }}
            />
            <div className="lens-selector-option-content">
              <span className="lens-selector-option-name">{lens.name}</span>
              <span className="lens-selector-option-description">{lens.description}</span>
            </div>
          </button>
        ))}
      </div>
    </div>
  );
}

