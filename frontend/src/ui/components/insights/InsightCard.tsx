import React, { memo } from 'react';
import type { Insight } from '@/types/insights';

interface InsightCardProps {
  insight: Insight;
  onView?: (insight: Insight) => void;
  compact?: boolean;
}

export const InsightCard = memo(function InsightCard({ insight, onView, compact = false }: InsightCardProps) {
  const handleClick = () => {
    if (onView && !insight.viewed_at) {
      onView(insight);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (onView && !insight.viewed_at && (e.key === 'Enter' || e.key === ' ')) {
      e.preventDefault();
      onView(insight);
    }
  };

  const ariaLabel = `${insight.insight_type} insight: ${insight.insight_text.substring(0, 50)}${insight.insight_text.length > 50 ? '...' : ''}`;

  const typeColors = {
    pattern: 'bg-blue-50 border-blue-200',
    contradiction: 'bg-red-50 border-red-200',
    growth: 'bg-green-50 border-green-200',
    alignment: 'bg-purple-50 border-purple-200'
  };

  const typeLabels = {
    pattern: 'Pattern',
    contradiction: 'Contradiction',
    growth: 'Growth',
    alignment: 'Alignment'
  };

  const confidenceColor = insight.confidence_score
    ? insight.confidence_score >= 0.8
      ? 'text-green-600'
      : insight.confidence_score >= 0.6
      ? 'text-yellow-600'
      : 'text-orange-600'
    : 'text-gray-600';

  if (compact) {
    return (
      <div
        className={`p-3 border rounded-lg cursor-pointer hover:shadow-md transition-shadow focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 ${typeColors[insight.insight_type] || 'bg-gray-50 border-gray-200'} ${!insight.viewed_at ? 'ring-2 ring-blue-300' : ''}`}
        onClick={handleClick}
        onKeyDown={handleKeyDown}
        role={onView ? "button" : "article"}
        tabIndex={onView && !insight.viewed_at ? 0 : undefined}
        aria-label={ariaLabel}
      >
        <div className="flex items-start justify-between mb-2">
          <span className="text-xs px-2 py-1 rounded bg-white text-gray-600">
            {typeLabels[insight.insight_type]}
          </span>
          {insight.confidence_score !== null && (
            <span className={`text-xs font-semibold ${confidenceColor}`}>
              {Math.round(insight.confidence_score * 100)}%
            </span>
          )}
        </div>
        <p className="text-sm text-gray-700 line-clamp-2">{insight.insight_text}</p>
        {!insight.viewed_at && (
          <span className="inline-block mt-2 text-xs text-blue-600 font-medium">
            New
          </span>
        )}
      </div>
    );
  }

  return (
    <article
      className={`p-4 border rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 ${typeColors[insight.insight_type] || 'bg-gray-50 border-gray-200'} ${!insight.viewed_at ? 'ring-2 ring-blue-300' : ''}`}
      aria-label={ariaLabel}
    >
      <div className="flex items-start justify-between mb-3">
        <div className="flex items-center gap-2">
          <span className="text-sm px-2 py-1 rounded bg-white text-gray-600 font-medium">
            {typeLabels[insight.insight_type]}
          </span>
          {insight.confidence_score !== null && (
            <span className={`text-sm font-semibold ${confidenceColor}`}>
              Confidence: {Math.round(insight.confidence_score * 100)}%
            </span>
          )}
        </div>
        {!insight.viewed_at && (
          <span className="text-xs px-2 py-1 rounded bg-blue-100 text-blue-700 font-medium">
            New
          </span>
        )}
      </div>
      <p className="text-gray-700 mb-3">{insight.insight_text}</p>
      {Object.keys(insight.supporting_data).length > 0 && (
        <div className="mb-3 p-3 bg-gray-50 rounded border border-gray-200">
          <strong className="text-sm text-gray-700 block mb-2">Supporting Data:</strong>
          <div className="space-y-1.5">
            {Object.entries(insight.supporting_data).map(([key, value]) => {
              // Format key name (e.g., "choice_count" -> "Choice Count")
              const formattedKey = key
                .split('_')
                .map(word => word.charAt(0).toUpperCase() + word.slice(1))
                .join(' ');
              
              // Format value based on type
              let formattedValue: React.ReactNode;
              if (Array.isArray(value)) {
                formattedValue = (
                  <ul className="list-disc list-inside ml-2 space-y-0.5">
                    {value.map((item, idx) => (
                      <li key={idx} className="text-gray-600">{String(item)}</li>
                    ))}
                  </ul>
                );
              } else if (typeof value === 'object' && value !== null) {
                formattedValue = (
                  <div className="ml-2 text-gray-600">
                    {JSON.stringify(value, null, 2)}
                  </div>
                );
              } else {
                formattedValue = <span className="text-gray-600">{String(value)}</span>;
              }
              
              return (
                <div key={key} className="text-xs">
                  <span className="font-medium text-gray-700">{formattedKey}:</span>
                  <div className="mt-0.5">{formattedValue}</div>
                </div>
              );
            })}
          </div>
        </div>
      )}
      <div className="flex items-center justify-between">
        <div className="flex gap-2 flex-wrap">
          {insight.tags.map(tag => (
            <span key={tag} className="text-xs px-2 py-1 rounded bg-gray-200 text-gray-600">
              {tag}
            </span>
          ))}
        </div>
              <span className="text-sm text-gray-600">
                {new Date(insight.generated_at).toLocaleDateString()}
              </span>
      </div>
    </article>
  );
});

