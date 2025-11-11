import React from 'react';
import type { Mentor } from '@/types/mentors';
import type { RelationshipData } from '@/types/relationships';
import { Button } from '@/ui/components/common/Button';

interface MentorCardProps {
  mentor: Mentor;
  relationship?: RelationshipData | null;
  isCurrentMentor?: boolean;
  onSelect?: () => void;
  onViewDetails?: () => void;
}

const levelNames: Record<number, string> = {
  1: 'Acquaintance',
  2: 'Student',
  3: 'Friend',
  4: 'Confidant',
};

const levelColors: Record<number, string> = {
  1: 'bg-gray-200 text-gray-700',
  2: 'bg-blue-200 text-blue-700',
  3: 'bg-green-200 text-green-700',
  4: 'bg-purple-200 text-purple-700',
};

export function MentorCard({
  mentor,
  relationship,
  isCurrentMentor = false,
  onSelect,
  onViewDetails,
}: MentorCardProps) {
  const level = relationship?.level || 1;
  const levelName = levelNames[level] || 'Unknown';
  const levelColor = levelColors[level] || levelColors[1];

  return (
    <div
      className={`bg-white rounded-lg shadow-md p-6 border-2 transition-all ${
        isCurrentMentor
          ? 'border-gray-700 ring-2 ring-gray-300'
          : 'border-gray-200 hover:border-gray-400'
      }`}
    >
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <h3 className="text-xl font-bold text-gray-900 mb-1">{mentor.name}</h3>
          <p className="text-sm text-gray-600 mb-2">{mentor.title}</p>
          <p className="text-sm text-gray-700">{mentor.description}</p>
        </div>
        {isCurrentMentor && (
          <span className="ml-4 px-3 py-1 bg-gray-700 text-white text-xs font-semibold rounded">
            Current
          </span>
        )}
      </div>

      {relationship ? (
        <div className="mb-4">
          <div className="flex items-center justify-between mb-2">
            <span className="text-sm font-medium text-gray-700">Relationship Level</span>
            <span className={`px-2 py-1 rounded text-xs font-semibold ${levelColor}`}>
              {levelName}
            </span>
          </div>
          <div className="space-y-1 text-xs text-gray-600">
            <div className="flex justify-between">
              <span>Understanding:</span>
              <span className="font-medium">{relationship.understanding}/100</span>
            </div>
            <div className="flex justify-between">
              <span>Trust:</span>
              <span className="font-medium">{relationship.trust}/100</span>
            </div>
            <div className="flex justify-between">
              <span>Impact:</span>
              <span className="font-medium">{relationship.impact}/100</span>
            </div>
          </div>
        </div>
      ) : (
        <div className="mb-4 text-sm text-gray-500 italic">Not yet met</div>
      )}

      <div className="flex gap-2">
        {onSelect && (
          <Button
            variant="primary"
            onClick={onSelect}
            className="flex-1"
            disabled={isCurrentMentor}
          >
            {isCurrentMentor ? 'Current Mentor' : 'Select Mentor'}
          </Button>
        )}
        {onViewDetails && (
          <Button variant="secondary" onClick={onViewDetails}>
            Details
          </Button>
        )}
      </div>
    </div>
  );
}

