import React, { useState } from 'react';
import type { IntentParseResult, ComplexityLevel, InteractionType } from '@/types/dialogue';
import { Button } from '@/ui/components/common/Button';
import { IntentParser } from './IntentParser';
import { ConceptExplainerInline } from './ConceptExplainerInline';

interface FreeTextInputProps {
  sessionId: string;
  mentorId: string;
  onFreeTextInteraction: (interactionType: InteractionType, playerInput: string, extractedData?: Record<string, any>) => void;
  onExplainConcept?: (concept: string, complexityLevel?: ComplexityLevel) => void;
}

export function FreeTextInput({ 
  sessionId, 
  mentorId, 
  onFreeTextInteraction,
  onExplainConcept 
}: FreeTextInputProps) {
  const [freeTextInput, setFreeTextInput] = useState('');
  const [detectedIntent, setDetectedIntent] = useState<IntentParseResult | null>(null);
  const [isProcessingIntent, setIsProcessingIntent] = useState(false);

  const handleFreeTextSubmit = async () => {
    if (!freeTextInput.trim()) return;

    setIsProcessingIntent(true);
    try {
      if (detectedIntent && detectedIntent.interaction_type !== 'general_dialogue') {
        // Use detected intent and call parent handler
        onFreeTextInteraction(
          detectedIntent.interaction_type as InteractionType,
          freeTextInput,
          detectedIntent.extracted_data
        );
        setFreeTextInput('');
        setDetectedIntent(null);
      } else {
        // Fallback to general dialogue
        onFreeTextInteraction('ask_question' as InteractionType, freeTextInput);
        setFreeTextInput('');
        setDetectedIntent(null);
      }
    } catch (err: any) {
      console.error('Failed to process free text:', err);
    } finally {
      setIsProcessingIntent(false);
    }
  };

  const handleIntentDetected = (intent: IntentParseResult) => {
    setDetectedIntent(intent);
  };

  return (
    <div className="space-y-3">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">
          Type your question, request, or message:
        </label>
        <textarea
          value={freeTextInput}
          onChange={(e) => setFreeTextInput(e.target.value)}
          placeholder="Type your question, request, or message..."
          className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:ring-2 focus:ring-gray-700 focus:border-transparent resize-none"
          rows={4}
        />
      </div>
      
      {sessionId && mentorId && (
        <IntentParser
          sessionId={sessionId}
          mentorId={mentorId}
          playerInput={freeTextInput}
          onIntentDetected={handleIntentDetected}
          onClear={() => setDetectedIntent(null)}
        />
      )}
      
      {detectedIntent?.extracted_data?.concept && onExplainConcept && (
        <ConceptExplainerInline
          concept={detectedIntent.extracted_data.concept}
          explanation={{
            explanation: `Would you like to learn about ${detectedIntent.extracted_data.concept}?`,
            complexity_level: 'beginner',
            follow_up_questions: [],
            related_concepts: [],
            understanding_boost: 0,
            sequence_number: 0
          }}
          onExpand={() => {
            if (detectedIntent?.extracted_data?.concept) {
              onExplainConcept(detectedIntent.extracted_data.concept);
            }
          }}
        />
      )}
      
      <div className="flex gap-2">
        <Button
          onClick={handleFreeTextSubmit}
          disabled={!freeTextInput.trim() || isProcessingIntent}
        >
          {isProcessingIntent ? 'Processing...' : 'Send'}
        </Button>
        <Button
          variant="secondary"
          onClick={() => {
            setFreeTextInput('');
            setDetectedIntent(null);
          }}
        >
          Clear
        </Button>
      </div>
    </div>
  );
}

