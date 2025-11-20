import React, { useEffect, useState, useRef } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useInvestigationStore } from '@/store/investigationStore';
import { InvestigationList } from '@/ui/components/investigations/InvestigationList';
import { InvestigationView } from '@/ui/components/investigations/InvestigationView';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import type { PhilosophicalInvestigation } from '@/types/investigations';
import './InvestigationsScreen.css';

export function InvestigationsScreen() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();
  const { state, isLoading, error, loadDiscovered, setActiveInvestigation } = useInvestigationStore();
  const [selectedInvestigation, setSelectedInvestigation] = useState<PhilosophicalInvestigation | null>(null);
  const hasLoadedRef = useRef<string | null>(null);

  useEffect(() => {
    // Only load if we have a sessionId and haven't loaded for this session yet
    if (sessionId && hasLoadedRef.current !== sessionId) {
      hasLoadedRef.current = sessionId;
      loadDiscovered(sessionId).catch((err) => {
        // Reset ref on error so we can retry
        hasLoadedRef.current = null;
        console.error('Failed to load investigations:', err);
      });
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sessionId]);

  const handleInvestigationSelect = (investigation: PhilosophicalInvestigation) => {
    setSelectedInvestigation(investigation);
    setActiveInvestigation(investigation);
  };

  const handleCloseInvestigation = () => {
    setSelectedInvestigation(null);
    setActiveInvestigation(null);
  };

  if (isLoading && state.discovered.length === 0) {
    return (
      <div className="investigations-screen">
        <div className="investigations-screen-loading">
          <LoadingSpinner size="lg" />
        </div>
      </div>
    );
  }

  return (
    <div className="investigations-screen">
      <header className="investigations-screen-header">
        <div className="investigations-screen-header-content">
          <Button variant="text" onClick={() => navigate(`/game/${sessionId}`)}>
            ← Back to Game
          </Button>
          <h1 className="investigations-screen-title">Philosophical Investigations</h1>
        </div>
      </header>

      {error && state.discovered.length === 0 && (
        <div className="investigations-screen-error">
          <ErrorMessage message={error} />
        </div>
      )}

      <main className="investigations-screen-main" id="main-content" role="main" aria-label="Philosophical Investigations">
        {selectedInvestigation ? (
          <div className="investigations-screen-content">
            <Button
              onClick={handleCloseInvestigation}
              variant="secondary"
              className="mb-4"
            >
              ← Back to List
            </Button>
            <InvestigationView
              sessionId={sessionId!}
              investigation={selectedInvestigation}
              onClose={handleCloseInvestigation}
            />
          </div>
        ) : (
          <div className="investigations-screen-content">
            <p className="text-gray-600 mb-4">
              Explore paradoxes, ethical dilemmas, and challenging questions that deepen your understanding.
            </p>
            <InvestigationList
              sessionId={sessionId!}
              onInvestigationSelect={handleInvestigationSelect}
            />
          </div>
        )}
      </main>
    </div>
  );
}

