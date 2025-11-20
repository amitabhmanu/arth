import React, { useEffect, useState, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useCreationStore } from '@/store/creationStore';
import { CreationCard } from '@/ui/components/creations/CreationCard';
import { CreationEditor } from '@/ui/components/creations/CreationEditor';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import type { CreateCreationRequest } from '@/services/api/creations';
import './CreationsScreen.css';

export function CreationsScreen() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();
  const { creations, isLoading, error, loadCreations, createCreation, releaseCreation } = useCreationStore();
  const [filter, setFilter] = useState<{ type?: string; released?: string }>({});
  const [isCreating, setIsCreating] = useState(false);

  useEffect(() => {
    if (sessionId) {
      loadCreations(sessionId, filter);
    }
  }, [sessionId, loadCreations, filter]);

  const handleCreate = useCallback(async (data: CreateCreationRequest) => {
    if (!sessionId) return;
    try {
      await createCreation(sessionId, data);
      setIsCreating(false);
      // Reload creations to show the new one
      await loadCreations(sessionId, filter);
    } catch (error) {
      console.error('Failed to create creation:', error);
      // Error is already handled by store
    }
  }, [sessionId, createCreation, loadCreations, filter]);

  const handleRelease = async (creationId: string) => {
    if (!sessionId) return;
    try {
      await releaseCreation(sessionId, creationId);
    } catch (error) {
      console.error('Failed to release creation:', error);
    }
  };

  if (isLoading && creations.length === 0) {
    return (
      <div className="creations-screen">
        <div className="creations-screen-loading">
          <LoadingSpinner size="lg" />
        </div>
      </div>
    );
  }

  return (
    <div className="creations-screen">
      <header className="creations-screen-header">
        <div className="creations-screen-header-content">
          <Button variant="text" onClick={() => navigate(`/game/${sessionId}`)}>
            ← Back to Game
          </Button>
          <h1 className="creations-screen-title">Your Creations</h1>
          <Button onClick={() => setIsCreating(true)} className="ml-auto">
            Create New
          </Button>
        </div>
        <div className="creations-screen-filters">
          <select
            value={filter.type || ''}
            onChange={(e) => setFilter({ ...filter, type: e.target.value || undefined })}
            className="creations-screen-filter"
          >
            <option value="">All Types</option>
            <option value="art">Art</option>
            <option value="writing">Writing</option>
            <option value="structure">Structure</option>
            <option value="teaching">Teaching</option>
          </select>
          <select
            value={filter.released || ''}
            onChange={(e) => setFilter({ ...filter, released: e.target.value || undefined })}
            className="creations-screen-filter"
          >
            <option value="">All Status</option>
            <option value="draft">Draft</option>
            <option value="released">Released</option>
          </select>
        </div>
      </header>

      {error && (
        <div className="creations-screen-error">
          <ErrorMessage message={error} />
        </div>
      )}

      {isCreating && (
        <div className="creations-screen-create-form">
          <div className="bg-white p-4 sm:p-6 rounded-lg shadow-sm border border-gray-200 mb-6">
            <div className="flex items-center justify-between mb-4">
              <h2 className="text-lg sm:text-xl font-semibold">Create New Creation</h2>
              <Button variant="text" onClick={() => setIsCreating(false)}>
                ×
              </Button>
            </div>
            <CreationEditor
              onSave={handleCreate}
              onCancel={() => setIsCreating(false)}
              isLoading={isLoading}
            />
          </div>
        </div>
      )}

      <main className="creations-screen-main">
        {creations.length === 0 ? (
          <div className="creations-screen-empty">
            <div className="text-center">
              <div className="text-6xl mb-4" aria-hidden="true">🎨</div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">No creations yet</h3>
              <p className="text-gray-600 mb-4 max-w-2xl mx-auto">
                Create philosophical works—art, writing, structures, teachings, gardens, or music—that express your understanding and leave a lasting impact on the world.
              </p>
              <div className="bg-green-50 border border-green-200 rounded-lg p-4 max-w-2xl mx-auto text-left">
                <h4 className="font-semibold text-green-900 mb-2 flex items-center gap-2">
                  <span>💡</span> How to create:
                </h4>
                <ol className="list-decimal list-inside space-y-2 text-sm text-green-800">
                  <li>Click the <strong>"Create New"</strong> button in the header above</li>
                  <li>Choose a creation type (Art, Writing, Structure, Teaching, Garden, or Music)</li>
                  <li>Enter a title and description for your creation</li>
                  <li>Click <strong>"Create"</strong> to bring it into the world</li>
                  <li>Your creations will appear here and can be released to have lasting impact</li>
                </ol>
              </div>
            </div>
          </div>
        ) : (
          <div className="creations-screen-grid">
            {creations.map((creation) => (
              <CreationCard
                key={creation.id}
                creation={creation}
                onView={() => {
                  if (sessionId) {
                    navigate(`/creations/${sessionId}/${creation.id}`);
                  }
                }}
                onRelease={() => handleRelease(creation.id)}
              />
            ))}
          </div>
        )}
      </main>
    </div>
  );
}

