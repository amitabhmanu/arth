import React from 'react';

interface RelationshipUpdateIndicatorProps {
  understandingDelta?: number;
  trustDelta?: number;
  impactDelta?: number;
  levelChanged?: boolean;
  onDismiss?: () => void;
}

export function RelationshipUpdateIndicator({
  understandingDelta = 0,
  trustDelta = 0,
  impactDelta = 0,
  levelChanged = false,
  onDismiss,
}: RelationshipUpdateIndicatorProps) {
  if (understandingDelta === 0 && trustDelta === 0 && impactDelta === 0 && !levelChanged) {
    return null;
  }

  const formatDelta = (delta: number) => {
    if (delta === 0) return null;
    const sign = delta > 0 ? '+' : '';
    return (
      <span className={delta > 0 ? 'text-green-600' : 'text-red-600'}>
        {sign}{delta}
      </span>
    );
  };

  return (
    <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-4">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          {levelChanged && (
            <div className="mb-2">
              <span className="text-sm font-semibold text-blue-900">
                Relationship Level Increased!
              </span>
            </div>
          )}
          <div className="text-sm text-gray-700 space-y-1">
            {understandingDelta !== 0 && (
              <div>
                Understanding: {formatDelta(understandingDelta)}
              </div>
            )}
            {trustDelta !== 0 && (
              <div>
                Trust: {formatDelta(trustDelta)}
              </div>
            )}
            {impactDelta !== 0 && (
              <div>
                Impact: {formatDelta(impactDelta)}
              </div>
            )}
          </div>
        </div>
        {onDismiss && (
          <button
            onClick={onDismiss}
            className="ml-4 text-gray-500 hover:text-gray-700"
            aria-label="Dismiss"
          >
            ×
          </button>
        )}
      </div>
    </div>
  );
}

