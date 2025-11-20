import React from 'react';
import { Target, Type, MessageSquare, BookOpen } from 'lucide-react';

export type DialogueMode = 'guided' | 'free_text' | 'proactive' | 'concepts';

interface DialogueModeSelectorProps {
  currentMode: DialogueMode;
  onModeChange: (mode: DialogueMode) => void;
  disabled?: boolean;
}

interface ModeOption {
  id: DialogueMode;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  description: string;
}

const MODES: ModeOption[] = [
  {
    id: 'guided',
    label: 'Guided',
    icon: Target,
    description: 'Choose from dialogue options'
  },
  {
    id: 'free_text',
    label: 'Free Text',
    icon: Type,
    description: 'Type your own response'
  },
  {
    id: 'proactive',
    label: 'Proactive',
    icon: MessageSquare,
    description: 'Initiate interactions'
  },
  {
    id: 'concepts',
    label: 'Concepts',
    icon: BookOpen,
    description: 'Explore concepts'
  }
];

export function DialogueModeSelector({ 
  currentMode, 
  onModeChange, 
  disabled = false 
}: DialogueModeSelectorProps) {
  return (
    <div className="flex items-center gap-2 p-2 bg-gray-50 rounded-lg border border-gray-200">
      {MODES.map((mode) => {
        const Icon = mode.icon;
        const isActive = currentMode === mode.id;
        
        return (
          <button
            key={mode.id}
            onClick={() => !disabled && onModeChange(mode.id)}
            disabled={disabled}
            className={`
              flex-1 flex flex-col items-center gap-1 px-4 py-3 rounded-md transition-all duration-200
              ${isActive 
                ? 'bg-gray-700 text-white shadow-md transform scale-105' 
                : 'bg-white text-gray-700 hover:bg-gray-100 hover:shadow-sm'
              }
              ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
            `}
            title={mode.description}
          >
            <Icon className={`w-5 h-5 ${isActive ? 'text-white' : 'text-gray-600'}`} />
            <span className="text-xs font-medium">{mode.label}</span>
          </button>
        );
      })}
    </div>
  );
}

