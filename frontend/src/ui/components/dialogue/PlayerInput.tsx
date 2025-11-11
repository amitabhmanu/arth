import React from 'react';
import type { DialogueOption } from '@/types/dialogue';
import { Button } from '@/ui/components/common/Button';

interface PlayerInputProps {
  options: DialogueOption[];
  onChoice: (optionId: string, optionText: string) => void;
  onMoreOptions?: () => void;
  isLoadingMoreOptions?: boolean;
}

export function PlayerInput({ options, onChoice, onMoreOptions, isLoadingMoreOptions = false }: PlayerInputProps) {
  if (options.length === 0) {
    return (
      <div className="text-center text-gray-500">
        <p>No options available</p>
      </div>
    );
  }

  return (
    <div className="space-y-3">
      <h3 className="text-sm font-medium text-gray-700 mb-3">Your response:</h3>
      <div className="space-y-2">
        {options.map((option) => (
          <button
            key={option.id}
            onClick={() => onChoice(option.id, option.text)}
            className="w-full text-left px-4 py-3 bg-white border-2 border-gray-300 rounded-lg hover:border-gray-700 hover:bg-gray-50 transition-colors"
          >
            <p className="font-medium text-gray-900">{option.text}</p>
            {option.description && (
              <p className="text-sm text-gray-600 mt-1">{option.description}</p>
            )}
          </button>
        ))}
      </div>
      {onMoreOptions && (
        <button
          onClick={onMoreOptions}
          disabled={isLoadingMoreOptions}
          className="w-full mt-3 px-4 py-2 text-sm text-gray-600 border border-gray-300 rounded-lg hover:bg-gray-50 hover:border-gray-400 disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
        >
          {isLoadingMoreOptions ? 'Generating more options...' : '+ More options'}
        </button>
      )}
    </div>
  );
}

