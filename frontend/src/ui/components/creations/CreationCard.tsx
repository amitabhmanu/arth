import React from 'react';
import type { Creation } from '@/services/api/creations';
import { Button } from '@/ui/components/common/Button';
import './CreationCard.css';

interface CreationCardProps {
  creation: Creation;
  onView?: () => void;
  onRelease?: () => void;
  onEdit?: () => void;
}

export function CreationCard({ creation, onView, onRelease, onEdit }: CreationCardProps) {
  const isReleased = creation.released === 'released';
  const isDraft = creation.released === 'draft';

  return (
    <div className={`creation-card ${creation.released}`}>
      <div className="creation-card-header">
        <h3 className="creation-card-title">{creation.title}</h3>
        <span className={`creation-card-status ${creation.released}`}>
          {creation.released}
        </span>
      </div>
      
      <p className="creation-card-description">{creation.description}</p>
      
      <div className="creation-card-meta">
        <span className="creation-card-type">{creation.creation_type}</span>
        {creation.version && (
          <span className="creation-card-version" title="Current version">
            v{creation.version}
          </span>
        )}
        {creation.impact_score > 0 && (
          <span className="creation-card-impact">
            Impact: {creation.impact_score.toFixed(1)}
          </span>
        )}
      </div>
      {creation.collaborators && creation.collaborators.length > 0 && (
        <div className="creation-card-collaborators">
          <span className="text-xs text-gray-600">
            {creation.collaborators.length} collaborator{creation.collaborators.length > 1 ? 's' : ''}
          </span>
        </div>
      )}
      
      <div className="creation-card-actions">
        {onView && (
          <Button onClick={onView} variant="secondary" size="small">
            View
          </Button>
        )}
        {isDraft && onRelease && (
          <Button onClick={onRelease} variant="primary" size="small">
            Release
          </Button>
        )}
        {isDraft && onEdit && (
          <Button onClick={onEdit} variant="secondary" size="small">
            Edit
          </Button>
        )}
      </div>
    </div>
  );
}

