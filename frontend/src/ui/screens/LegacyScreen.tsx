import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useLegacyStore } from '@/store/legacyStore';
import { LegacyItemCard } from '@/ui/components/legacy/LegacyItemCard';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import { useToastStore } from '@/store/toastStore';
import './LegacyScreen.css';

export function LegacyScreen() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();
  const { legacyItems, impactSummary, isLoading, error, loadLegacy, loadImpactSummary, recalculatePersistence } = useLegacyStore();
  const { showToast } = useToastStore();
  const [filter, setFilter] = useState<{ type?: string; min_persistence?: number }>({});
  const [isRecalculating, setIsRecalculating] = useState(false);

  useEffect(() => {
    if (sessionId) {
      loadLegacy(sessionId, filter);
      loadImpactSummary(sessionId).catch((error) => {
        // Silently handle impact summary errors - it's not critical
        console.warn('Failed to load impact summary:', error);
      });
    }
  }, [sessionId, loadLegacy, loadImpactSummary, filter]);

  const handleRecalculate = async () => {
    if (!sessionId || isRecalculating) return;
    setIsRecalculating(true);
    try {
      const result = await recalculatePersistence(sessionId);
      showToast(
        result.message || `Recalculated persistence for ${legacyItems.length} legacy items`,
        'success'
      );
      // Reload legacy items and impact summary to show updated scores
      await loadLegacy(sessionId, filter);
      await loadImpactSummary(sessionId).catch(() => {
        // Silently fail - not critical
      });
    } catch (error: any) {
      console.error('Failed to recalculate persistence:', error);
      showToast(
        error.message || 'Failed to recalculate persistence scores',
        'error'
      );
    } finally {
      setIsRecalculating(false);
    }
  };

  if (isLoading && legacyItems.length === 0) {
    return (
      <div className="legacy-screen">
        <div className="legacy-screen-loading">
          <LoadingSpinner size="lg" />
        </div>
      </div>
    );
  }

  return (
    <div className="legacy-screen">
      <header className="legacy-screen-header">
        <div className="legacy-screen-header-content">
          <Button variant="text" onClick={() => navigate(`/game/${sessionId}`)}>
            ← Back to Game
          </Button>
          <h1 className="legacy-screen-title">Your Legacy</h1>
          <Button 
            variant="secondary" 
            onClick={handleRecalculate} 
            disabled={isLoading || isRecalculating}
            isLoading={isRecalculating}
          >
            Recalculate Persistence
          </Button>
        </div>
        {impactSummary && (
          <div className="legacy-screen-summary">
            <div className="legacy-screen-summary-item">
              <span className="legacy-screen-summary-label">Total Items:</span>
              <span className="legacy-screen-summary-value">{impactSummary.total_legacy_items}</span>
            </div>
            <div className="legacy-screen-summary-item">
              <span className="legacy-screen-summary-label">Avg Persistence:</span>
              <span className="legacy-screen-summary-value">
                {(impactSummary.average_persistence * 100).toFixed(0)}%
              </span>
            </div>
          </div>
        )}
        <div className="legacy-screen-filters">
          <select
            value={filter.type || ''}
            onChange={(e) => setFilter({ ...filter, type: e.target.value || undefined })}
            className="legacy-screen-filter"
          >
            <option value="">All Types</option>
            <option value="creation">Creation</option>
            <option value="teaching">Teaching</option>
            <option value="relationship">Relationship</option>
            <option value="action">Action</option>
          </select>
        </div>
      </header>

      {error && (
        <div className="legacy-screen-error">
          <ErrorMessage message={error} />
        </div>
      )}

      <main className="legacy-screen-main">
        {legacyItems.length === 0 ? (
          <div className="legacy-screen-empty">
            <div className="text-center">
              <div className="text-6xl mb-4" aria-hidden="true">🌳</div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">No legacy items yet</h3>
              <p className="text-gray-600 mb-4 max-w-2xl mx-auto">
                Legacy represents the lasting impact of your actions, creations, teachings, and relationships. As you play, your choices will create ripples that persist through time.
              </p>
              <div className="bg-purple-50 border border-purple-200 rounded-lg p-4 max-w-2xl mx-auto text-left">
                <h4 className="font-semibold text-purple-900 mb-2 flex items-center gap-2">
                  <span>💡</span> How legacy is created:
                </h4>
                <ul className="list-disc list-inside space-y-2 text-sm text-purple-800">
                  <li><strong>Create works</strong> in the Creations screen and release them to the world</li>
                  <li><strong>Teach and share</strong> your philosophical insights with others</li>
                  <li><strong>Build relationships</strong> with mentors and NPCs that have lasting impact</li>
                  <li><strong>Make meaningful choices</strong> in dialogue and questlines</li>
                  <li>Your legacy items will appear here with persistence scores showing their lasting influence</li>
                </ul>
              </div>
            </div>
          </div>
        ) : (
          <div className="legacy-screen-grid">
            {legacyItems.map((legacy) => (
              <LegacyItemCard
                key={legacy.id}
                legacy={legacy}
                onView={() => navigate(`/legacy/${sessionId}/${legacy.id}`)}
                onMutate={() => {
                  // TODO: Open mutation dialog
                  console.log('Mutate legacy:', legacy.id);
                }}
              />
            ))}
          </div>
        )}
      </main>
    </div>
  );
}

