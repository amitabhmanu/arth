import React, { useState, useEffect, useRef } from 'react';
import { Search, Loader2, AlertCircle } from 'lucide-react';
import { dialogueApi } from '@/services/api/dialogue';
import type { IntentParseResult, InteractionType } from '@/types/dialogue';

interface IntentParserProps {
  sessionId: string;
  mentorId: string;
  playerInput: string;
  onIntentDetected?: (intent: IntentParseResult) => void;
  onClear?: () => void;
}

const DEBOUNCE_MS = 500;

export function IntentParser({ sessionId, mentorId, playerInput, onIntentDetected, onClear }: IntentParserProps) {
  const [intentResult, setIntentResult] = useState<IntentParseResult | null>(null);
  const [isParsing, setIsParsing] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const debounceTimerRef = useRef<NodeJS.Timeout | null>(null);

  useEffect(() => {
    // Clear previous timer
    if (debounceTimerRef.current) {
      clearTimeout(debounceTimerRef.current);
    }

    // Reset state if input is empty
    if (!playerInput.trim()) {
      setIntentResult(null);
      setError(null);
      if (onClear) {
        onClear();
      }
      return;
    }

    // Debounce parsing
    setIsParsing(true);
    debounceTimerRef.current = setTimeout(async () => {
      try {
        const result = await dialogueApi.parseIntent({
          session_id: sessionId,
          mentor_id: mentorId,
          player_input: playerInput
        });
        setIntentResult(result);
        setError(null);
        if (onIntentDetected) {
          onIntentDetected(result);
        }
      } catch (err: any) {
        setError(err.message || 'Failed to parse intent');
        setIntentResult(null);
      } finally {
        setIsParsing(false);
      }
    }, DEBOUNCE_MS);

    return () => {
      if (debounceTimerRef.current) {
        clearTimeout(debounceTimerRef.current);
      }
    };
  }, [playerInput, sessionId, mentorId, onIntentDetected, onClear]);

  if (!playerInput.trim()) {
    return null;
  }

  const getConfidenceColor = (confidence: number) => {
    if (confidence >= 0.7) return 'text-green-600';
    if (confidence >= 0.4) return 'text-yellow-600';
    return 'text-red-600';
  };

  const getConfidenceLabel = (confidence: number) => {
    if (confidence >= 0.7) return 'High';
    if (confidence >= 0.4) return 'Medium';
    return 'Low';
  };

  const formatInteractionType = (type: InteractionType | 'general_dialogue') => {
    return type
      .split('_')
      .map(word => word.charAt(0).toUpperCase() + word.slice(1))
      .join(' ');
  };

  return (
    <div className="mt-2 p-3 bg-blue-50 border border-blue-200 rounded-lg">
      {isParsing ? (
        <div className="flex items-center gap-2 text-sm text-blue-700">
          <Loader2 className="w-4 h-4 animate-spin" />
          <span>Detecting intent...</span>
        </div>
      ) : error ? (
        <div className="flex items-center gap-2 text-sm text-red-700">
          <AlertCircle className="w-4 h-4" />
          <span>{error}</span>
        </div>
      ) : intentResult ? (
        <div className="space-y-2">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2">
              <Search className="w-4 h-4 text-blue-600" />
              <span className="text-sm font-medium text-gray-900">
                Detected: {formatInteractionType(intentResult.interaction_type)}
              </span>
            </div>
            <span className={`text-xs font-medium ${getConfidenceColor(intentResult.confidence)}`}>
              {getConfidenceLabel(intentResult.confidence)} confidence ({Math.round(intentResult.confidence * 100)}%)
            </span>
          </div>
          {intentResult.reasoning && (
            <p className="text-xs text-gray-600 italic">{intentResult.reasoning}</p>
          )}
          {intentResult.extracted_data && Object.keys(intentResult.extracted_data).length > 0 && (
            <div className="text-xs text-gray-600">
              <span className="font-medium">Extracted: </span>
              {Object.entries(intentResult.extracted_data)
                .filter(([_, value]) => value)
                .map(([key, value]) => `${key}: ${value}`)
                .join(', ')}
            </div>
          )}
        </div>
      ) : null}
    </div>
  );
}

