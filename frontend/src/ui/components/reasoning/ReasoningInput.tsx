import React, { useState } from 'react';
import { Button } from '@/ui/components/common/Button';

interface ReasoningInputProps {
  onSubmit: (reasoning: string) => Promise<void>;
  isLoading?: boolean;
  placeholder?: string;
}

export function ReasoningInput({ onSubmit, isLoading = false, placeholder = "Explain your reasoning..." }: ReasoningInputProps) {
  const [reasoning, setReasoning] = useState('');

  const handleSubmit = async () => {
    if (reasoning.trim()) {
      await onSubmit(reasoning);
      setReasoning('');
    }
  };

  return (
    <div className="space-y-2">
      <label htmlFor="reasoning-input" className="block text-sm font-medium text-gray-700">
        Free-Text Reasoning <span className="text-gray-500 font-normal">(optional)</span>
      </label>
      <textarea
        id="reasoning-input"
        value={reasoning}
        onChange={(e) => setReasoning(e.target.value)}
        placeholder={placeholder}
        className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-gray-500 min-h-[120px]"
        rows={5}
        aria-required="false"
        aria-describedby="reasoning-help"
      />
      <p id="reasoning-help" className="sr-only">Explain your reasoning for this choice in free text (optional)</p>
      <Button onClick={handleSubmit} isLoading={isLoading} disabled={!reasoning.trim()}>
        Submit Reasoning
      </Button>
    </div>
  );
}

