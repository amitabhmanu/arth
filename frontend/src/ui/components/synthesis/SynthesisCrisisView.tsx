import React, { useState } from 'react';
import { Button } from '@/ui/components/common/Button';
import type { SynthesisCrisis } from '@/types/synthesis';

interface SynthesisCrisisViewProps {
  crisis: SynthesisCrisis;
  onResolve: (resolution: {
    choice: string;
    reasoning: string;
    synthesis_approach: string;
  }) => Promise<void>;
  isLoading?: boolean;
}

export function SynthesisCrisisView({ crisis, onResolve, isLoading = false }: SynthesisCrisisViewProps) {
  const [choice, setChoice] = useState('');
  const [reasoning, setReasoning] = useState('');
  const [synthesisApproach, setSynthesisApproach] = useState('integrative');

  const handleResolve = async () => {
    if (choice.trim() && reasoning.trim()) {
      await onResolve({
        choice,
        reasoning,
        synthesis_approach: synthesisApproach
      });
    }
  };

  if (crisis.resolved_at && crisis.player_resolution) {
    return (
      <div className="bg-orange-50 border-2 border-orange-300 rounded-lg p-6">
        <h2 className="text-2xl font-bold text-gray-900 mb-4">Crisis Resolved</h2>
        <div className="space-y-4">
          <div>
            <h3 className="font-semibold text-gray-900 mb-2">Your Resolution:</h3>
            <p className="text-gray-700">{crisis.player_resolution.choice}</p>
          </div>
          <div>
            <h3 className="font-semibold text-gray-900 mb-2">Your Reasoning:</h3>
            <p className="text-gray-700">{crisis.player_resolution.reasoning}</p>
          </div>
          {crisis.player_resolution.synthesis_score !== undefined && (
            <div>
              <h3 className="font-semibold text-gray-900 mb-2">Synthesis Score:</h3>
              <p className="text-2xl font-bold text-orange-600">
                {Math.round(crisis.player_resolution.synthesis_score)}/100
              </p>
            </div>
          )}
          {crisis.player_resolution.evaluation && (
            <div>
              <h3 className="font-semibold text-gray-900 mb-2">Evaluation:</h3>
              <p className="text-gray-700">{crisis.player_resolution.evaluation}</p>
            </div>
          )}
        </div>
      </div>
    );
  }

  return (
    <div 
      className="bg-orange-50 border-2 border-orange-300 rounded-lg p-4 sm:p-6"
      role="dialog"
      aria-labelledby="crisis-title"
      aria-describedby="crisis-situation"
      aria-modal="true"
    >
      <h2 id="crisis-title" className="text-xl sm:text-2xl font-bold text-gray-900 mb-4">A Moment of Conflict</h2>
      
      <div className="mb-6">
        <h3 className="font-semibold text-gray-900 mb-2">The Situation:</h3>
        <p id="crisis-situation" className="text-gray-700 text-lg">{crisis.crisis_state.situation}</p>
      </div>

      <div className="mb-6">
        <h3 className="font-semibold text-gray-900 mb-3">Conflicting Perspectives:</h3>
        <div className="space-y-3">
          {crisis.conflicting_philosophies.map((philosophy, index) => (
            <div key={index} className="bg-white rounded p-4 border border-orange-200">
              <div className="flex items-center gap-2 mb-2">
                <span className="font-medium text-gray-800 capitalize">{philosophy.philosophy}</span>
                <span className="text-sm text-gray-500">({philosophy.mentor_id})</span>
              </div>
              <p className="text-gray-700">{philosophy.position}</p>
            </div>
          ))}
        </div>
      </div>

      <div className="space-y-4">
        <div>
          <label htmlFor="crisis-choice" className="block text-sm font-medium text-gray-700 mb-1">
            What will you do?
          </label>
          <input
            id="crisis-choice"
            type="text"
            value={choice}
            onChange={(e) => setChoice(e.target.value)}
            placeholder="Describe your choice..."
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-orange-500"
            aria-required="true"
            aria-invalid={!choice.trim() ? "false" : undefined}
            aria-describedby="choice-help"
          />
          <p id="choice-help" className="sr-only">Describe what action you will take to resolve this conflict</p>
        </div>

        <div>
          <label htmlFor="crisis-reasoning" className="block text-sm font-medium text-gray-700 mb-1">
            Explain your reasoning
          </label>
          <textarea
            id="crisis-reasoning"
            value={reasoning}
            onChange={(e) => setReasoning(e.target.value)}
            placeholder="How do you reconcile these conflicting perspectives?"
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-orange-500 min-h-[120px]"
            rows={5}
            aria-required="true"
            aria-invalid={!reasoning.trim() ? "false" : undefined}
            aria-describedby="reasoning-help"
          />
          <p id="reasoning-help" className="sr-only">Explain how you reconcile the conflicting perspectives</p>
        </div>

        <div>
          <label htmlFor="crisis-approach" className="block text-sm font-medium text-gray-700 mb-1">
            Synthesis Approach
          </label>
          <select
            id="crisis-approach"
            value={synthesisApproach}
            onChange={(e) => setSynthesisApproach(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-orange-500"
            aria-describedby="approach-help"
          >
            <option value="integrative">Integrative - Find a way to honor both</option>
            <option value="prioritize_community">Prioritize Community</option>
            <option value="prioritize_promise">Prioritize Promise</option>
          </select>
          <p id="approach-help" className="sr-only">Choose how you want to approach resolving this conflict</p>
        </div>

        <Button
          onClick={handleResolve}
          isLoading={isLoading}
          disabled={!choice.trim() || !reasoning.trim()}
          className="w-full"
        >
          Resolve Crisis
        </Button>
      </div>
    </div>
  );
}

