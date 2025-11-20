import React, { useState } from 'react';
import { ChevronDown, ChevronUp, BookOpen, ExternalLink } from 'lucide-react';
import type { ConceptExplanation, ComplexityLevel } from '@/types/dialogue';

interface ConceptExplainerInlineProps {
  concept: string;
  explanation: ConceptExplanation;
  onExpand?: () => void;
}

const COMPLEXITY_LABELS: Record<ComplexityLevel, string> = {
  beginner: 'Beginner',
  intermediate: 'Intermediate',
  advanced: 'Advanced'
};

const COMPLEXITY_COLORS: Record<ComplexityLevel, string> = {
  beginner: 'bg-green-100 text-green-800',
  intermediate: 'bg-blue-100 text-blue-800',
  advanced: 'bg-purple-100 text-purple-800'
};

export function ConceptExplainerInline({ concept, explanation, onExpand }: ConceptExplainerInlineProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  const handleToggle = () => {
    setIsExpanded(!isExpanded);
  };

  return (
    <div className="border border-gray-200 rounded-lg overflow-hidden">
      <button
        onClick={handleToggle}
        className="w-full flex items-center justify-between p-3 bg-gray-50 hover:bg-gray-100 transition-colors"
      >
        <div className="flex items-center gap-2">
          <BookOpen className="w-4 h-4 text-gray-600" />
          <span className="font-medium text-gray-900">{concept}</span>
          <span className={`px-2 py-0.5 rounded text-xs font-medium ${COMPLEXITY_COLORS[explanation.complexity_level]}`}>
            {COMPLEXITY_LABELS[explanation.complexity_level]}
          </span>
        </div>
        {isExpanded ? (
          <ChevronUp className="w-4 h-4 text-gray-600" />
        ) : (
          <ChevronDown className="w-4 h-4 text-gray-600" />
        )}
      </button>

      {isExpanded && (
        <div className="p-4 bg-white border-t border-gray-200">
          <p className="text-gray-700 text-sm leading-relaxed mb-4 whitespace-pre-wrap">
            {explanation.explanation}
          </p>
          {onExpand && (
            <button
              onClick={onExpand}
              className="text-sm text-blue-600 hover:text-blue-800 flex items-center gap-1"
            >
              View full explanation
              <ExternalLink className="w-3 h-3" />
            </button>
          )}
        </div>
      )}
    </div>
  );
}

