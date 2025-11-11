import React from 'react';
import type { RelationshipData } from '@/types/relationships';
import type { Mentor } from '@/types/mentors';

interface RelationshipCardProps {
  relationship: RelationshipData;
  mentor?: Mentor;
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

export function RelationshipCard({ relationship, mentor, onViewDetails }: RelationshipCardProps) {
  const levelName = levelNames[relationship.level] || 'Unknown';
  const levelColor = levelColors[relationship.level] || levelColors[1];
  const average = Math.round(
    (relationship.understanding + relationship.trust + relationship.impact) / 3
  );

  return (
    <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
      <div className="flex items-start justify-between mb-4">
        <div>
          <h3 className="text-lg font-bold text-gray-900 mb-1">
            {mentor?.name || relationship.mentorId}
          </h3>
          {mentor && <p className="text-sm text-gray-600">{mentor.title}</p>}
        </div>
        <span className={`px-3 py-1 rounded text-sm font-semibold ${levelColor}`}>
          {levelName}
        </span>
      </div>

      <div className="mb-4">
        <div className="flex items-center justify-between mb-2">
          <span className="text-sm font-medium text-gray-700">Overall Progress</span>
          <span className="text-sm font-bold text-gray-900">{average}%</span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-2">
          <div
            className={`h-2 rounded-full transition-all ${
              relationship.level >= 4
                ? 'bg-purple-600'
                : relationship.level >= 3
                ? 'bg-green-600'
                : relationship.level >= 2
                ? 'bg-blue-600'
                : 'bg-gray-600'
            }`}
            style={{ width: `${average}%` }}
          />
        </div>
      </div>

      <div className="grid grid-cols-3 gap-4 mb-4">
        <div>
          <div className="text-xs text-gray-600 mb-1">Understanding</div>
          <div className="text-lg font-semibold text-gray-900">{relationship.understanding}</div>
        </div>
        <div>
          <div className="text-xs text-gray-600 mb-1">Trust</div>
          <div className="text-lg font-semibold text-gray-900">{relationship.trust}</div>
        </div>
        <div>
          <div className="text-xs text-gray-600 mb-1">Impact</div>
          <div className="text-lg font-semibold text-gray-900">{relationship.impact}</div>
        </div>
      </div>

      {relationship.progressionHistory && relationship.progressionHistory.length > 0 && (
        <div className="mb-4 pt-4 border-t border-gray-200">
          <div className="text-xs font-medium text-gray-700 mb-2">Progression History</div>
          <div className="space-y-1">
            {relationship.progressionHistory.slice(-3).map((entry, idx) => (
              <div key={idx} className="text-xs text-gray-600">
                {new Date(entry.timestamp).toLocaleDateString()} - Reached{' '}
                {levelNames[entry.level]} ({entry.trigger})
              </div>
            ))}
          </div>
        </div>
      )}

      {onViewDetails && (
        <button
          onClick={onViewDetails}
          className="w-full mt-4 text-sm text-gray-600 hover:text-gray-900 underline"
        >
          View Full Details
        </button>
      )}
    </div>
  );
}

