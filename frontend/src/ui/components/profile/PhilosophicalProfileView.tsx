import React from 'react';
import type { PhilosophicalProfileData } from '@/types/profile';

interface PhilosophicalProfileViewProps {
  profile: PhilosophicalProfileData;
  compact?: boolean;
}

const traditionColors: Record<string, string> = {
  stoicism: 'bg-blue-500',
  buddhism: 'bg-orange-500',
  existentialism: 'bg-purple-500',
  confucianism: 'bg-red-500',
};

const traditionNames: Record<string, string> = {
  stoicism: 'Stoicism',
  buddhism: 'Buddhism',
  existentialism: 'Existentialism',
  confucianism: 'Confucianism',
};

export function PhilosophicalProfileView({
  profile,
  compact = false,
}: PhilosophicalProfileViewProps) {
  const alignmentScores = profile.alignmentScores || {};
  const dominantTraditions = profile.dominantTraditions || [];
  const choicePatterns = profile.choicePatterns || [];

  if (compact) {
    return (
      <div className="bg-white rounded-lg shadow-md p-4 border border-gray-200">
        <h3 className="text-lg font-bold text-gray-900 mb-3">Philosophical Profile</h3>
        <div className="space-y-2">
          {dominantTraditions.slice(0, 3).map((tradition) => (
            <div key={tradition.tradition} className="flex items-center justify-between">
              <span className="text-sm text-gray-700">
                {traditionNames[tradition.tradition] || tradition.tradition}
              </span>
              <span className="text-sm font-semibold text-gray-900">{tradition.score}%</span>
            </div>
          ))}
        </div>
      </div>
    );
  }

  return (
    <div className="bg-white rounded-lg shadow-md p-6 border border-gray-200">
      <h2 className="text-2xl font-bold text-gray-900 mb-6">Philosophical Profile</h2>

      {/* Alignment Scores */}
      <div className="mb-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Alignment Scores</h3>
        <div className="space-y-3">
          {Object.entries(alignmentScores)
            .sort(([, a], [, b]) => (b || 0) - (a || 0))
            .map(([tradition, score]) => (
              <div key={tradition}>
                <div className="flex items-center justify-between mb-1">
                  <span className="text-sm font-medium text-gray-700">
                    {traditionNames[tradition] || tradition}
                  </span>
                  <span className="text-sm font-semibold text-gray-900">{score}%</span>
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className={`h-2 rounded-full transition-all ${
                      traditionColors[tradition] || 'bg-gray-500'
                    }`}
                    style={{ width: `${score}%` }}
                  />
                </div>
              </div>
            ))}
        </div>
      </div>

      {/* Dominant Traditions */}
      {dominantTraditions.length > 0 && (
        <div className="mb-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Dominant Traditions</h3>
          <div className="flex flex-wrap gap-2">
            {dominantTraditions.map((tradition) => (
              <span
                key={tradition.tradition}
                className={`px-3 py-1 rounded-full text-sm font-medium text-white ${
                  traditionColors[tradition.tradition] || 'bg-gray-500'
                }`}
              >
                {traditionNames[tradition.tradition] || tradition.tradition} ({tradition.score}%)
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Choice Patterns */}
      {choicePatterns.length > 0 && (
        <div>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Choice Patterns</h3>
          <div className="space-y-2">
            {choicePatterns
              .sort((a, b) => b.frequency - a.frequency)
              .slice(0, 5)
              .map((pattern, idx) => (
                <div
                  key={idx}
                  className="flex items-center justify-between p-2 bg-gray-50 rounded"
                >
                  <div>
                    <span className="text-sm font-medium text-gray-900">{pattern.pattern}</span>
                    <div className="text-xs text-gray-600">
                      {pattern.traditions.join(', ')}
                    </div>
                  </div>
                  <span className="text-sm font-semibold text-gray-700">
                    {pattern.frequency}x
                  </span>
                </div>
              ))}
          </div>
        </div>
      )}

      {profile.lastUpdated && (
        <div className="mt-6 text-xs text-gray-500">
          Last updated: {new Date(profile.lastUpdated).toLocaleString()}
        </div>
      )}
    </div>
  );
}

