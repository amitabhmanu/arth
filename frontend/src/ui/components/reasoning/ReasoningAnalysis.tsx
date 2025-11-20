import React, { memo } from 'react';
import type { ReasoningAnalysis as ReasoningAnalysisType } from '@/types/reasoning';

interface ReasoningAnalysisProps {
  analysis: ReasoningAnalysisType;
}

export const ReasoningAnalysis = memo(function ReasoningAnalysis({ analysis }: ReasoningAnalysisProps) {
  return (
    <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 space-y-4" role="region" aria-labelledby="reasoning-analysis-title" aria-live="polite">
      <h3 id="reasoning-analysis-title" className="font-semibold text-gray-900">Reasoning Analysis</h3>

      {analysis.philosophical_frameworks.length > 0 && (
        <div role="group" aria-labelledby="frameworks-heading">
          <h4 id="frameworks-heading" className="text-sm font-medium text-gray-700 mb-2">Philosophical Frameworks Detected:</h4>
          <div className="space-y-2">
            {analysis.philosophical_frameworks.map((framework, index) => (
              <div key={index} className="bg-white rounded p-2 border border-blue-100">
                <div className="flex items-center justify-between mb-1">
                  <span className="font-medium text-gray-800 capitalize">{framework.framework}</span>
                  <span className="text-sm text-gray-600">
                    {Math.round(framework.confidence * 100)}% confidence
                  </span>
                </div>
                {framework.indicators.length > 0 && (
                  <div className="flex gap-1 flex-wrap mt-1">
                    {framework.indicators.map((indicator, i) => (
                      <span key={i} className="text-xs px-1.5 py-0.5 rounded bg-blue-100 text-blue-700">
                        {indicator}
                      </span>
                    ))}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      <div role="group" aria-labelledby="quality-heading">
        <h4 id="quality-heading" className="text-sm font-medium text-gray-700 mb-2">Reasoning Quality:</h4>
        <div className="bg-white rounded p-2 border border-blue-100">
          <div className="flex items-center gap-2 mb-2">
            <span className="text-sm text-gray-600">Score:</span>
            <span className="font-semibold text-gray-800">
              {Math.round(analysis.reasoning_quality.score * 100)}%
            </span>
          </div>
          {analysis.reasoning_quality.strengths.length > 0 && (
            <div className="mb-2">
              <span className="text-xs text-green-600 font-medium">Strengths: </span>
              <span className="text-xs text-gray-600">
                {analysis.reasoning_quality.strengths.join(', ')}
              </span>
            </div>
          )}
          {analysis.reasoning_quality.weaknesses.length > 0 && (
            <div>
              <span className="text-xs text-orange-600 font-medium">Areas to consider: </span>
              <span className="text-xs text-gray-600">
                {analysis.reasoning_quality.weaknesses.join(', ')}
              </span>
            </div>
          )}
        </div>
      </div>

      <div role="group" aria-labelledby="alignment-heading">
        <h4 id="alignment-heading" className="text-sm font-medium text-gray-700 mb-2">Alignment with Choice:</h4>
        <div className="bg-white rounded p-2 border border-blue-100">
          <div className="flex items-center gap-2">
            <div className="flex-1 bg-gray-200 rounded-full h-2">
              <div
                className="bg-blue-500 h-2 rounded-full"
                style={{ width: `${analysis.alignment_with_choice * 100}%` }}
              />
            </div>
            <span className="text-sm font-semibold text-gray-800">
              {Math.round(analysis.alignment_with_choice * 100)}%
            </span>
          </div>
        </div>
      </div>

      {analysis.suggestions && (
        <div role="group" aria-labelledby="suggestions-heading">
          <h4 id="suggestions-heading" className="text-sm font-medium text-gray-700 mb-2">Suggestions:</h4>
          <p className="text-sm text-gray-600 bg-white rounded p-2 border border-blue-100">
            {analysis.suggestions}
          </p>
        </div>
      )}
    </div>
  );
});

