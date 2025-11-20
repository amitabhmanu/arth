import React from 'react';
import type { MentorPerspective } from '@/types/dialogue';
import { Button } from '@/ui/components/common/Button';

interface PerspectiveCardProps {
  perspective: MentorPerspective;
  onContinue: (mentorId: string) => void;
  isCurrentMentor: boolean;
}

const levelNames: Record<number, string> = {
  1: 'Acquaintance',
  2: 'Student',
  3: 'Friend',
  4: 'Confidant',
};

export function PerspectiveCard({
  perspective,
  onContinue,
  isCurrentMentor,
}: PerspectiveCardProps) {
  const levelName = levelNames[perspective.relationship_level] || 'Unknown';

  return (
    <div
      className={`bg-white rounded-lg shadow-md p-6 border-2 ${
        isCurrentMentor
          ? 'border-blue-500 ring-2 ring-blue-200'
          : 'border-gray-200'
      }`}
    >
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <h3 className="text-xl font-bold text-gray-900 mb-1">
            {perspective.mentor_name}
          </h3>
          <p className="text-sm text-gray-600 mb-2">{perspective.mentor_title}</p>
          <div className="flex items-center gap-2 text-xs text-gray-500">
            <span>Relationship: {levelName} (Level {perspective.relationship_level})</span>
            <span>•</span>
            <span>Understanding: {perspective.understanding}/100</span>
          </div>
        </div>
        {isCurrentMentor && (
          <span className="px-2 py-1 bg-blue-100 text-blue-700 text-xs font-semibold rounded">
            Current Mentor
          </span>
        )}
      </div>

      <div className="mb-4">
        <p className="text-gray-700 leading-relaxed whitespace-pre-wrap">
          {perspective.perspective}
        </p>
      </div>

      <div className="flex justify-end">
        <Button
          onClick={() => onContinue(perspective.mentor_id)}
          variant="primary"
        >
          Continue with {perspective.mentor_name}
        </Button>
      </div>
    </div>
  );
}

