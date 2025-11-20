import React, { useEffect, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useLensStore } from '@/store/lensStore';
import { LensSelector } from '@/ui/components/lens/LensSelector';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import './LensScreen.css';

export function LensScreen() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();
  const { availableLenses, activeLens, lensHistory, isLoading, error, loadAvailableLenses, loadActiveLens, loadLensHistory } = useLensStore();
  const hasLoadedRef = useRef<string | null>(null);

  useEffect(() => {
    // Only load if we have a sessionId and haven't loaded for this session yet
    if (sessionId && hasLoadedRef.current !== sessionId) {
      hasLoadedRef.current = sessionId;
      loadAvailableLenses().catch((err) => {
        console.error('Failed to load available lenses:', err);
      });
      loadActiveLens(sessionId).catch((err) => {
        console.error('Failed to load active lens:', err);
        hasLoadedRef.current = null; // Reset on error
      });
      loadLensHistory(sessionId).catch((err) => {
        // Silently fail - history is not critical
        console.warn('Failed to load lens history:', err);
      });
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sessionId]);

  if (isLoading && availableLenses.length === 0) {
    return (
      <div className="lens-screen">
        <div className="lens-screen-loading">
          <LoadingSpinner size="lg" />
        </div>
      </div>
    );
  }

  return (
    <div className="lens-screen">
      <header className="lens-screen-header">
        <Button variant="text" onClick={() => navigate(`/game/${sessionId}`)}>
          ← Back to Game
        </Button>
        <h1 className="lens-screen-title">Philosophical Lenses</h1>
      </header>

      {error && (
        <div className="lens-screen-error">
          <ErrorMessage message={error} />
        </div>
      )}

      <main className="lens-screen-main">
        {sessionId && (
          <LensSelector
            sessionId={sessionId}
            onLensChange={async () => {
              // Reload history after change (active lens is already updated by setActiveLens)
              // Don't reload active lens - it's already updated by setActiveLens
              if (sessionId) {
                await loadLensHistory(sessionId);
              }
            }}
          />
        )}

        {lensHistory && lensHistory.history.length > 0 && (
          <div className="lens-screen-history">
            <h2 className="lens-screen-history-title">Lens History</h2>
            <p className="lens-screen-history-stats">
              Total switches: {lensHistory.total_switches}
            </p>
            <div className="lens-screen-history-list">
              {lensHistory.history.map((entry, index) => (
                <div key={index} className="lens-screen-history-item">
                  <span className="lens-screen-history-lens">{entry.lens}</span>
                  <span className="lens-screen-history-time">
                    {new Date(entry.switched_at).toLocaleString()}
                  </span>
                </div>
              ))}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

