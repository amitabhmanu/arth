import React, { useState } from 'react';
import { Button } from '@/ui/components/common/Button';
import type { ReflectionPrompt as ReflectionPromptType } from '@/types/journal';

interface ReflectionPromptProps {
  prompt: ReflectionPromptType;
  onAnswer: (response: string) => Promise<void>;
  isLoading?: boolean;
}

export function ReflectionPrompt({ prompt, onAnswer, isLoading = false }: ReflectionPromptProps) {
  const [response, setResponse] = useState(prompt.player_response || '');

  const handleSubmit = async () => {
    if (response.trim()) {
      await onAnswer(response);
    }
  };

  if (prompt.answered) {
    return (
      <div className="bg-purple-50 border border-purple-200 rounded-lg p-4" role="region" aria-labelledby="reflection-prompt-title-answered" aria-describedby="reflection-prompt-text-answered">
        <h3 id="reflection-prompt-title-answered" className="font-semibold text-gray-900 mb-2">Reflection Question</h3>
        <p id="reflection-prompt-text-answered" className="text-gray-700 mb-3">{prompt.prompt_text}</p>
        <div className="bg-white rounded p-3 border border-purple-100">
          <p className="text-sm text-gray-600 mb-1">Your Response:</p>
          <p className="text-gray-800">{prompt.player_response}</p>
        </div>
        {prompt.answered_at && (
          <p className="text-xs text-gray-500 mt-2">
            Answered on {new Date(prompt.answered_at).toLocaleDateString()}
          </p>
        )}
      </div>
    );
  }

  return (
    <div className="bg-purple-50 border border-purple-200 rounded-lg p-4" role="region" aria-labelledby="reflection-prompt-title" aria-describedby="reflection-prompt-text">
      <h3 id="reflection-prompt-title" className="font-semibold text-gray-900 mb-2">Reflection Question</h3>
      <p id="reflection-prompt-text" className="text-gray-700 mb-3">{prompt.prompt_text}</p>
      <label htmlFor="reflection-response" className="sr-only">
        Your reflection response
      </label>
      <textarea
        id="reflection-response"
        value={response}
        onChange={(e) => setResponse(e.target.value)}
        placeholder="Your response..."
        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-purple-500 min-h-[100px] mb-3"
        rows={4}
        aria-required="true"
        aria-invalid={!response.trim() ? "false" : undefined}
        aria-describedby="reflection-response-help"
      />
      <p id="reflection-response-help" className="sr-only">Enter your reflection on the question above</p>
      <Button onClick={handleSubmit} isLoading={isLoading} disabled={!response.trim()}>
        Submit Reflection
      </Button>
    </div>
  );
}

