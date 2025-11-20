import React, { useEffect, useState, lazy, Suspense, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useInsightsStore } from '@/store/insightsStore';
import { InsightCard } from '@/ui/components/insights/InsightCard';
import { InsightCardSkeleton } from '@/ui/components/insights/InsightCardSkeleton';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import { ProgressBar } from '@/ui/components/common/ProgressBar';
import { InsightsErrorBoundary } from '@/ui/components/insights/InsightsErrorBoundary';
import type { Insight } from '@/types/insights';
import { patternsApi } from '@/services/api/patterns';
import type { PatternAnalysis } from '@/types/insights';
import './InsightsScreen.css';

// Lazy load PatternVisualization since it includes Recharts (heavy library)
const PatternVisualization = lazy(() => import('@/ui/components/insights/PatternVisualization').then(module => ({ default: module.PatternVisualization })));

export function InsightsScreen() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();
  const { insights, unviewedCount, isLoading, error, loadInsights, generateInsights, markViewed } = useInsightsStore();
  const [selectedInsight, setSelectedInsight] = useState<Insight | null>(null);
  const [patterns, setPatterns] = useState<PatternAnalysis[]>([]);
  const [isGenerating, setIsGenerating] = useState(false);
  const [isLoadingPatterns, setIsLoadingPatterns] = useState(false);
  const [generationProgress, setGenerationProgress] = useState(0);

  const sessionIdValue = sessionId; // TypeScript guard

  const loadPatterns = useCallback(async () => {
    if (!sessionIdValue) return;
    setIsLoadingPatterns(true);
    try {
      const response = await patternsApi.getPatterns(sessionIdValue);
      setPatterns(response.patterns);
    } catch (err) {
      console.error('Failed to load patterns:', err);
    } finally {
      setIsLoadingPatterns(false);
    }
  }, [sessionIdValue]);

  useEffect(() => {
    if (sessionIdValue) {
      loadInsights(sessionIdValue);
      loadPatterns();
    }
  }, [sessionIdValue, loadInsights, loadPatterns]);

  const handleGenerateInsights = useCallback(async () => {
    if (!sessionIdValue) return;
    setIsGenerating(true);
    setGenerationProgress(0);
    
    // Simulate progress for better UX
    const progressInterval = setInterval(() => {
      setGenerationProgress(prev => {
        if (prev >= 90) return prev; // Don't go to 100 until done
        return prev + 10;
      });
    }, 500);
    
    try {
      await generateInsights(sessionIdValue);
      setGenerationProgress(100);
      loadInsights(sessionIdValue);
      loadPatterns();
    } catch (err: any) {
      // Error is already handled by store and displayed via error state
      setGenerationProgress(0);
    } finally {
      clearInterval(progressInterval);
      setIsGenerating(false);
      setTimeout(() => setGenerationProgress(0), 1000); // Reset after 1s
    }
  }, [sessionIdValue, generateInsights, loadInsights, loadPatterns]);

  const handleInsightView = async (insight: Insight) => {
    if (!sessionIdValue || insight.viewed_at) return;
    try {
      await markViewed(sessionIdValue, insight.id);
      setSelectedInsight({ ...insight, viewed_at: new Date().toISOString() });
    } catch (err) {
      console.error('Failed to mark insight viewed:', err);
    }
  };

  if (isLoading && insights.length === 0) {
    return (
      <div className="insights-screen">
        <div className="insights-screen-loading">
          <LoadingSpinner size="lg" />
        </div>
      </div>
    );
  }

  if (!sessionId) {
    return (
      <div className="p-8 text-center text-gray-500">
        <p>No active session. Please start a game session first.</p>
      </div>
    );
  }

  return (
    <InsightsErrorBoundary>
      <div className="insights-screen">
        <header className="insights-screen-header">
          <div className="insights-screen-header-content">
            <Button variant="text" onClick={() => navigate(`/game/${sessionId}`)}>
              ← Back to Game
            </Button>
            <h1 className="insights-screen-title">Insights</h1>
            <Button onClick={handleGenerateInsights} isLoading={isGenerating}>
              Generate Insights
            </Button>
          </div>
          {unviewedCount > 0 && (
            <div className="insights-screen-header-notification">
              <p className="text-sm text-blue-600 mt-2">
                {unviewedCount} new insight{unviewedCount !== 1 ? 's' : ''}
              </p>
            </div>
          )}
        </header>

        {error && (
          <div className="insights-screen-error">
            <ErrorMessage message={error} />
          </div>
        )}

        <main className="insights-screen-main" id="main-content" role="main" aria-label="Insights">

          {selectedInsight ? (
            <div className="bg-white p-4 sm:p-6 rounded-lg shadow-sm border border-gray-200 mb-6">
              <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 mb-4">
                <h2 className="text-xl sm:text-2xl font-semibold">Insight Details</h2>
                <Button variant="secondary" onClick={() => setSelectedInsight(null)}>
                  Back to List
                </Button>
              </div>
              <InsightCard insight={selectedInsight} />
            </div>
          ) : (
            <>
              <div className="mb-6">
                <h2 className="text-xl font-semibold mb-4">Your Insights</h2>
                {isLoading ? (
                  <div className="space-y-4" role="status" aria-live="polite" aria-label="Loading insights">
                    {[1, 2, 3].map((i) => (
                      <InsightCardSkeleton key={i} />
                    ))}
                  </div>
                ) : insights.length === 0 ? (
                  <div className="insights-screen-empty" role="status" aria-live="polite">
                    <div className="max-w-md mx-auto">
                      <div className="text-6xl mb-4" aria-hidden="true">💡</div>
                      <h3 className="text-xl font-semibold text-gray-900 mb-2">No insights yet</h3>
                      <p className="text-gray-600 mb-4">
                        Insights help you discover patterns, contradictions, and growth in your philosophical journey. Generate insights to see what the AI has learned about your choices and reflections.
                      </p>
                      <div className="space-y-4">
                        <Button onClick={handleGenerateInsights} isLoading={isGenerating} disabled={isGenerating}>
                          Generate Insights
                        </Button>
                        {isGenerating && (
                          <div className="mt-4">
                            <ProgressBar
                              progress={generationProgress}
                              label="Generating insights..."
                              showPercentage
                              ariaLabel="Insight generation progress"
                            />
                          </div>
                        )}
                      </div>
                      <p className="text-sm text-gray-600 mt-4">
                        Insights are generated based on your journal entries, choices, and relationships with mentors.
                      </p>
                    </div>
                  </div>
                ) : (
                  <div className="insights-screen-content" role="list" aria-label="Insights list" aria-live="polite" aria-atomic="false">
                    {insights.map(insight => (
                      <div key={insight.id} role="listitem">
                        <InsightCard
                          insight={insight}
                          onView={handleInsightView}
                        />
                      </div>
                    ))}
                  </div>
                )}
              </div>

              {patterns.length > 0 && (
                <div className="mb-6">
                  <h2 className="text-xl font-semibold mb-4">Pattern Analysis</h2>
                  {isLoadingPatterns ? (
                    <div className="flex justify-center py-12">
                      <LoadingSpinner />
                    </div>
                  ) : (
                    <div className="space-y-4">
                      {patterns.map(pattern => (
                        <Suspense key={pattern.id} fallback={<div className="flex justify-center py-8"><LoadingSpinner /></div>}>
                          <PatternVisualization pattern={pattern} />
                        </Suspense>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </>
          )}
        </main>
      </div>
    </InsightsErrorBoundary>
  );
}

