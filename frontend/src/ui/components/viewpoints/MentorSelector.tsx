import React from 'react';
import type { Mentor } from '@/services/api/mentors';
import type { RelationshipData } from '@/types/relationships';

interface MentorSelectorProps {
  mentors: Mentor[];
  selectedMentorIds: string[];
  onSelectionChange: (ids: string[]) => void;
  relationships: RelationshipData[];
}

const levelNames: Record<number, string> = {
  1: 'Acquaintance',
  2: 'Student',
  3: 'Friend',
  4: 'Confidant',
};

export function MentorSelector({
  mentors,
  selectedMentorIds,
  onSelectionChange,
  relationships,
}: MentorSelectorProps) {
  const handleToggle = (mentorId: string) => {
    if (selectedMentorIds.includes(mentorId)) {
      onSelectionChange(selectedMentorIds.filter((id) => id !== mentorId));
    } else {
      onSelectionChange([...selectedMentorIds, mentorId]);
    }
  };

  const getRelationship = (mentorId: string) => {
    return relationships.find((r) => r.mentorId === mentorId);
  };

  return (
    <div className="space-y-3">
      <h3 className="text-lg font-semibold text-gray-800 mb-4">
        Select Mentors to View Perspectives
      </h3>
      <div className="space-y-2">
        {mentors.map((mentor) => {
          const relationship = getRelationship(mentor.id);
          const isSelected = selectedMentorIds.includes(mentor.id);
          const level = relationship?.level || 1;
          const levelName = levelNames[level] || 'Unknown';

          return (
            <label
              key={mentor.id}
              className={`flex items-start p-4 rounded-lg border-2 cursor-pointer transition-all ${
                isSelected
                  ? 'border-blue-500 bg-blue-50'
                  : 'border-gray-200 bg-white hover:border-gray-300'
              }`}
            >
              <input
                type="checkbox"
                checked={isSelected}
                onChange={() => handleToggle(mentor.id)}
                className="mt-1 mr-3 w-5 h-5 text-blue-600 border-gray-300 rounded focus:ring-blue-500"
              />
              <div className="flex-1">
                <div className="flex items-center justify-between">
                  <div>
                    <h4 className="font-semibold text-gray-900">{mentor.name}</h4>
                    <p className="text-sm text-gray-600">{mentor.title}</p>
                  </div>
                  {relationship && (
                    <span className="text-xs px-2 py-1 bg-gray-100 text-gray-700 rounded">
                      {levelName} (Level {level})
                    </span>
                  )}
                </div>
                <p className="text-sm text-gray-500 mt-1">{mentor.description}</p>
              </div>
            </label>
          );
        })}
      </div>
      {selectedMentorIds.length === 0 && (
        <p className="text-sm text-amber-600 mt-2">
          Please select at least one mentor to view perspectives.
        </p>
      )}
    </div>
  );
}

