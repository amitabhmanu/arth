import React, { useState, useEffect } from 'react';
import { Lightbulb, X } from 'lucide-react';
import type { DialogueOption, IntentParseResult, ComplexityLevel, InteractionType } from '@/types/dialogue';
import { Button } from '@/ui/components/common/Button';
import { ReasoningInput } from '@/ui/components/reasoning/ReasoningInput';
import { IntentParser } from './IntentParser';
import { ConceptExplainerInline } from './ConceptExplainerInline';
import { dialogueApi } from '@/services/api/dialogue';
import type { DialogueMode } from './DialogueModeSelector';

interface PlayerInputProps {
  options: DialogueOption[];
  onChoice: (optionId: string, optionText: string, reasoning?: string) => void;
  onMoreOptions?: () => void;
  isLoadingMoreOptions?: boolean;
  enableFreeTextReasoning?: boolean;
  onReasoningAnalysis?: (reasoning: string) => Promise<void>;
  sessionId?: string;
  mentorId?: string;
  onExplainConcept?: (concept: string, complexityLevel?: ComplexityLevel) => void;
  onFreeTextInteraction?: (interactionType: InteractionType, playerInput: string, extractedData?: Record<string, any>) => void;
  currentSequence?: number;
  mode?: DialogueMode;
}

export function PlayerInput({ 
  options, 
  onChoice, 
  onMoreOptions, 
  isLoadingMoreOptions = false,
  enableFreeTextReasoning = false,
  onReasoningAnalysis,
  sessionId,
  mentorId,
  onExplainConcept,
  onFreeTextInteraction,
  currentSequence,
  mode = 'guided'
}: PlayerInputProps) {
  const [selectedOption, setSelectedOption] = useState<string | null>(null);
  const [showReasoning, setShowReasoning] = useState(false);
  const [isAnalyzingReasoning, setIsAnalyzingReasoning] = useState(false);
  const [freeTextInput, setFreeTextInput] = useState('');
  const [detectedIntent, setDetectedIntent] = useState<IntentParseResult | null>(null);
  const [isProcessingIntent, setIsProcessingIntent] = useState(false);

  // Reset state when mode changes
  useEffect(() => {
    if (mode !== 'free_text') {
      setFreeTextInput('');
      setDetectedIntent(null);
    }
    if (mode !== 'guided') {
      setSelectedOption(null);
      setShowReasoning(false);
    }
  }, [mode]);

  // Only show guided mode content - check this after hooks
  if (mode !== 'guided') {
    return null;
  }

  if (options.length === 0) {
    return (
      <div className="text-center text-gray-500">
        <p>No options available</p>
      </div>
    );
  }

  const handleOptionClick = (optionId: string, optionText: string) => {
    // Always proceed immediately - reasoning is optional
    onChoice(optionId, optionText);
    setSelectedOption(null);
    setShowReasoning(false);
  };

  const handleAddReasoning = (optionId: string) => {
    setSelectedOption(optionId);
    setShowReasoning(true);
  };

  const handleReasoningSubmit = async (reasoning: string) => {
    if (!selectedOption) return;
    
    const option = options.find(opt => opt.id === selectedOption);
    if (!option) return;

    setIsAnalyzingReasoning(true);
    try {
      if (onReasoningAnalysis && reasoning.trim()) {
        await onReasoningAnalysis(reasoning);
      }
      onChoice(selectedOption, option.text, reasoning || undefined);
      setSelectedOption(null);
      setShowReasoning(false);
    } catch (err: any) {
      // Still proceed with choice even if analysis fails
      // Analysis is optional enhancement, not critical for choice flow
      onChoice(selectedOption, option.text, reasoning || undefined);
      setSelectedOption(null);
      setShowReasoning(false);
    } finally {
      setIsAnalyzingReasoning(false);
    }
  };

  return (
    <div className="space-y-3">
      {showReasoning && selectedOption ? (
        <div className="space-y-3">
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-3 mb-3">
            <p className="text-sm text-gray-700 mb-2">
              <strong>Selected:</strong> {options.find(opt => opt.id === selectedOption)?.text}
            </p>
            <ReasoningInput
              onSubmit={handleReasoningSubmit}
              isLoading={isAnalyzingReasoning}
              placeholder="Explain your reasoning for this choice... (optional)"
            />
          </div>
          <div className="flex gap-2">
            <Button
              variant="secondary"
              onClick={() => {
                // Skip reasoning and proceed
                const option = options.find(opt => opt.id === selectedOption);
                if (option) {
                  onChoice(selectedOption, option.text);
                }
                setShowReasoning(false);
                setSelectedOption(null);
              }}
            >
              Skip & Continue
            </Button>
            <Button
              variant="text"
              onClick={() => {
                setShowReasoning(false);
                setSelectedOption(null);
              }}
            >
              <X className="w-4 h-4 mr-1" />
              Cancel
            </Button>
          </div>
        </div>
      ) : (
        <>
          <div className="space-y-2">
            {options.map((option) => (
              <div key={option.id} className="flex items-stretch gap-2">
                <button
                  onClick={() => handleOptionClick(option.id, option.text)}
                  className="flex-1 text-left px-4 py-3 bg-white border-2 border-gray-300 rounded-lg hover:border-gray-700 hover:bg-gray-50 transition-colors"
                >
                  <p className="font-medium text-gray-900">{option.text}</p>
                  {option.description && (
                    <p className="text-sm text-gray-600 mt-1">{option.description}</p>
                  )}
                </button>
                {enableFreeTextReasoning && (
                  <button
                    onClick={() => handleAddReasoning(option.id)}
                    className="px-3 py-3 text-gray-500 hover:text-gray-700 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors flex items-center justify-center"
                    title="Add reasoning for this choice"
                    aria-label="Add reasoning"
                  >
                    <Lightbulb className="w-4 h-4" />
                  </button>
                )}
              </div>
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
        </>
      )}
    </div>
  );
}

