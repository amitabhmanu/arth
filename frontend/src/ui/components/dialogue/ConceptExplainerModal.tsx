import React, { useState } from 'react';
import { X, BookOpen, ChevronRight, Sparkles } from 'lucide-react';
import type { ConceptExplanation, ComplexityLevel } from '@/types/dialogue';
import { Button } from '@/ui/components/common/Button';

interface ConceptExplainerModalProps {
  concept: string;
  explanation: ConceptExplanation;
  mentorId: string;
  onClose: () => void;
  onFollowUpQuestion?: (question: string) => void;
  onRelatedConcept?: (concept: string) => void;
  onSwitchComplexity?: (level: ComplexityLevel) => void;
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

export function ConceptExplainerModal({
  concept,
  explanation,
  mentorId,
  onClose,
  onFollowUpQuestion,
  onRelatedConcept,
  onSwitchComplexity
}: ConceptExplainerModalProps) {
  const [selectedComplexity, setSelectedComplexity] = useState<ComplexityLevel>(explanation.complexity_level);

  const handleComplexitySwitch = (level: ComplexityLevel) => {
    setSelectedComplexity(level);
    if (onSwitchComplexity) {
      onSwitchComplexity(level);
    }
  };

  return (
    <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50">
      <div className="bg-white rounded-lg shadow-xl w-full max-w-3xl max-h-[90vh] overflow-hidden flex flex-col">
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div className="flex items-center gap-3">
            <BookOpen className="w-6 h-6 text-gray-700" />
            <div>
              <h2 className="text-2xl font-semibold text-gray-900">Understanding {concept}</h2>
              <div className="flex items-center gap-2 mt-1">
                <span className={`px-2 py-1 rounded text-xs font-medium ${COMPLEXITY_COLORS[explanation.complexity_level]}`}>
                  {COMPLEXITY_LABELS[explanation.complexity_level]} Level
                </span>
                {explanation.understanding_boost > 0 && (
                  <span className="text-xs text-gray-600 flex items-center gap-1">
                    <Sparkles className="w-3 h-3" />
                    +{explanation.understanding_boost} understanding
                  </span>
                )}
              </div>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-gray-400 hover:text-gray-600 transition-colors"
          >
            <X className="w-6 h-6" />
          </button>
        </div>

        <div className="flex-1 overflow-y-auto p-6 space-y-6">
          <div>
            <h3 className="text-lg font-semibold text-gray-900 mb-3">Explanation</h3>
            <div className="prose max-w-none">
              <p className="text-gray-700 leading-relaxed whitespace-pre-wrap">
                {explanation.explanation}
              </p>
            </div>
          </div>

          {explanation.follow_up_questions.length > 0 && (
            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-3">Follow-up Questions</h3>
              <div className="space-y-2">
                {explanation.follow_up_questions.map((question, index) => (
                  <button
                    key={index}
                    onClick={() => onFollowUpQuestion?.(question)}
                    className="w-full text-left p-3 bg-gray-50 hover:bg-gray-100 rounded-lg border border-gray-200 transition-colors flex items-center justify-between group"
                  >
                    <span className="text-gray-700">{question}</span>
                    <ChevronRight className="w-4 h-4 text-gray-400 group-hover:text-gray-600" />
                  </button>
                ))}
              </div>
            </div>
          )}

          {explanation.related_concepts.length > 0 && (
            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-3">Related Concepts</h3>
              <div className="flex flex-wrap gap-2">
                {explanation.related_concepts.map((relatedConcept, index) => (
                  <button
                    key={index}
                    onClick={() => onRelatedConcept?.(relatedConcept)}
                    className="px-3 py-1 bg-blue-50 hover:bg-blue-100 text-blue-700 rounded-full text-sm transition-colors border border-blue-200"
                  >
                    {relatedConcept}
                  </button>
                ))}
              </div>
            </div>
          )}

          {onSwitchComplexity && (
            <div>
              <h3 className="text-lg font-semibold text-gray-900 mb-3">Complexity Level</h3>
              <div className="flex gap-2">
                {(['beginner', 'intermediate', 'advanced'] as ComplexityLevel[]).map((level) => (
                  <button
                    key={level}
                    onClick={() => handleComplexitySwitch(level)}
                    className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                      selectedComplexity === level
                        ? COMPLEXITY_COLORS[level]
                        : 'bg-gray-100 text-gray-600 hover:bg-gray-200'
                    }`}
                  >
                    {COMPLEXITY_LABELS[level]}
                  </button>
                ))}
              </div>
            </div>
          )}
        </div>

        <div className="border-t border-gray-200 p-6 flex justify-end">
          <Button onClick={onClose}>Close</Button>
        </div>
      </div>
    </div>
  );
}

