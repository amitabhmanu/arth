import React, { useState } from 'react';
import type { Memory } from '@/types/memories';
import { Button } from '@/ui/components/common/Button';
import { ConfirmDialog } from '@/ui/components/common/ConfirmDialog';
import { Bookmark, Trash2, Calendar } from 'lucide-react';
import './MemoryCard.css';

interface MemoryCardProps {
  memory: Memory;
  onDelete: (memoryId: string) => void;
}

export function MemoryCard({ memory, onDelete }: MemoryCardProps) {
  const [showDeleteConfirm, setShowDeleteConfirm] = useState(false);

  const getSignificanceColor = (score: string) => {
    switch (score) {
      case 'profound':
        return '#8b5cf6';
      case 'high':
        return '#6366f1';
      case 'normal':
        return '#3b82f6';
      case 'low':
        return '#94a3b8';
      default:
        return '#3b82f6';
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      year: 'numeric',
      month: 'long',
      day: 'numeric',
    });
  };

  return (
    <>
      <div className="memory-card" style={{ borderLeftColor: getSignificanceColor(memory.significance_score) }}>
        <div className="memory-card-header">
          <div className="memory-card-title-group">
            <Bookmark className="memory-card-icon" style={{ color: getSignificanceColor(memory.significance_score) }} />
            <h3 className="memory-card-title">{memory.title}</h3>
          </div>
          <Button
            variant="text"
            size="sm"
            onClick={() => setShowDeleteConfirm(true)}
            className="memory-card-delete"
          >
            <Trash2 size={16} />
          </Button>
        </div>

        <p className="memory-card-description">{memory.description}</p>

        <div className="memory-card-meta">
          <span className="memory-card-type">{memory.memory_type}</span>
          {memory.source_type && (
            <span className="memory-card-source">from {memory.source_type}</span>
          )}
        </div>

        <div className="memory-card-footer">
          <div className="memory-card-date">
            <Calendar size={14} />
            <span>{formatDate(memory.created_at)}</span>
          </div>
          <span
            className="memory-card-significance"
            style={{ color: getSignificanceColor(memory.significance_score) }}
          >
            {memory.significance_score}
          </span>
        </div>
      </div>

      <ConfirmDialog
        isOpen={showDeleteConfirm}
        title="Delete Memory"
        message="Are you sure you want to delete this memory? This action cannot be undone."
        onConfirm={() => {
          onDelete(memory.id);
          setShowDeleteConfirm(false);
        }}
        onCancel={() => setShowDeleteConfirm(false)}
      />
    </>
  );
}

