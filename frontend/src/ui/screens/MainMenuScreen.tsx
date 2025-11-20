import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '@/store/authStore';
import { useGameStore } from '@/store/gameStore';
import { useRelationshipStore } from '@/store/relationshipStore';
import { useProfileStore } from '@/store/profileStore';
import { useRegionStore } from '@/store/regionStore';
import { useTimeStore } from '@/store/timeStore';
import { useWorldStateStore } from '@/store/worldStateStore';
import { useJournalStore } from '@/store/journalStore';
import { useInsightsStore } from '@/store/insightsStore';
import { sessionsApi } from '@/services/api/sessions';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import { AttentionPointsDisplay } from '@/ui/components/time/AttentionPointsDisplay';
import { StateChangeIndicator } from '@/ui/components/worldState/StateChangeIndicator';
import { PhilosophicalProfileView } from '@/ui/components/profile/PhilosophicalProfileView';
import type { GameSession } from '@/types/game';

export function MainMenuScreen() {
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const { createSession } = useGameStore();
  const { currentRegionId, regions, loadRegions, manager: regionManager } = useRegionStore();
  const { manager: timeManager, loadTimeAllocation } = useTimeStore();
  const { manager: worldStateManager, loadWorldState } = useWorldStateStore();
  const { manager: journalManager, loadEntries } = useJournalStore();
  const { insights, unviewedCount, loadInsights } = useInsightsStore();
  const [sessions, setSessions] = useState<Omit<GameSession, 'game_state'>[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [deletingId, setDeletingId] = useState<string | null>(null);
  const [selectedSessionId, setSelectedSessionId] = useState<string | null>(null);

  useEffect(() => {
    // Only load sessions if user is authenticated
    if (user) {
      loadSessions();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  useEffect(() => {
    if (selectedSessionId) {
      loadRegions(selectedSessionId);
      loadTimeAllocation(selectedSessionId);
      loadWorldState(selectedSessionId);
      loadEntries(selectedSessionId).catch(() => {});
      loadInsights(selectedSessionId).catch(() => {});
    }
  }, [selectedSessionId, loadRegions, loadTimeAllocation, loadWorldState, loadEntries, loadInsights]);

  const loadSessions = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await sessionsApi.listSessions();
      setSessions(data);
    } catch (err: any) {
      setError(err.message || 'Failed to load sessions');
    } finally {
      setIsLoading(false);
    }
  };

  const handleCreateSession = async () => {
    try {
      await createSession();
      const newSessions = await sessionsApi.listSessions();
      setSessions(newSessions);
      if (newSessions.length > 0) {
        navigate(`/game/${newSessions[0].id}`);
      }
    } catch (err: any) {
      setError(err.message || 'Failed to create session');
    }
  };

  const handleContinue = (sessionId: string) => {
    navigate(`/game/${sessionId}`);
  };

  const handleSelectMentor = (sessionId: string) => {
    navigate(`/mentors/${sessionId}`);
  };

  const handleViewRelationships = (sessionId: string) => {
    navigate(`/relationships/${sessionId}`);
  };

  const handleViewProfile = (sessionId: string) => {
    navigate(`/profile/${sessionId}`);
  };

  const handleDelete = async (sessionId: string, e: React.MouseEvent) => {
    e.stopPropagation();
    if (!confirm('Are you sure you want to delete this journey?')) {
      return;
    }

    setDeletingId(sessionId);
    try {
      await sessionsApi.deleteSession(sessionId);
      await loadSessions();
    } catch (err: any) {
      setError(err.message || 'Failed to delete session');
    } finally {
      setDeletingId(null);
    }
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    const now = new Date();
    const diffMs = now.getTime() - date.getTime();
    const diffMins = Math.floor(diffMs / 60000);
    const diffHours = Math.floor(diffMs / 3600000);
    const diffDays = Math.floor(diffMs / 86400000);

    if (diffMins < 1) return 'Just now';
    if (diffMins < 60) return `${diffMins} minute${diffMins > 1 ? 's' : ''} ago`;
    if (diffHours < 24) return `${diffHours} hour${diffHours > 1 ? 's' : ''} ago`;
    if (diffDays < 7) return `${diffDays} day${diffDays > 1 ? 's' : ''} ago`;
    return date.toLocaleDateString();
  };

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-900">ARTH</h1>
        <div className="flex items-center gap-4">
          <Button variant="text" onClick={() => navigate('/settings')}>
            Settings
          </Button>
          <Button variant="text" onClick={logout}>
            Logout
          </Button>
        </div>
      </header>

      <main className="max-w-4xl mx-auto px-6 py-8">
        <div className="mb-6 flex justify-between items-center">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            Welcome back, {user?.username}
          </h2>
          <Button
            variant="secondary"
            onClick={() => navigate('/replayability')}
          >
            Replayability Options
          </Button>
        </div>

        {error && <ErrorMessage message={error} onRetry={loadSessions} />}

        {/* Quick Stats for Latest Session */}
        {sessions.length > 0 && !isLoading && (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
            {selectedSessionId && timeManager && (
              <div className="bg-white rounded-lg shadow-md p-4">
                <h3 className="text-sm font-semibold text-gray-700 mb-2">Attention Points</h3>
                <AttentionPointsDisplay compact={true} />
                <Button
                  variant="secondary"
                  onClick={() => navigate(`/time/${selectedSessionId}`)}
                  className="w-full text-sm mt-2"
                >
                  Manage Time
                </Button>
              </div>
            )}
            {selectedSessionId && currentRegionId && (
              <div className="bg-white rounded-lg shadow-md p-4">
                <h3 className="text-sm font-semibold text-gray-700 mb-2">Current Location</h3>
                <div className="flex items-center gap-2 mb-3">
                  <span className="text-sm text-gray-900">
                    {regions.find(r => r.id === currentRegionId)?.name || currentRegionId}
                  </span>
                  <StateChangeIndicator
                    regionId={currentRegionId}
                    regionState={regionManager?.getRegionState(currentRegionId)}
                  />
                </div>
                <Button
                  variant="secondary"
                  onClick={() => navigate(`/regions/${selectedSessionId}`)}
                  className="w-full text-sm"
                >
                  View Regions
                </Button>
              </div>
            )}
            {selectedSessionId && worldStateManager && (
              <div className="bg-white rounded-lg shadow-md p-4">
                <h3 className="text-sm font-semibold text-gray-700 mb-2">World State</h3>
                <p className="text-xs text-gray-600 mb-3">
                  {worldStateManager.getWorldState().consequenceQueue.length > 0
                    ? `${worldStateManager.getWorldState().consequenceQueue.length} pending changes`
                    : 'No pending changes'}
                </p>
                <Button
                  variant="secondary"
                  onClick={() => navigate(`/world-state/${selectedSessionId}`)}
                  className="w-full text-sm"
                >
                  View World State
                </Button>
              </div>
            )}
            <div className="bg-white rounded-lg shadow-md p-4">
              <h3 className="text-sm font-semibold text-gray-700 mb-2">Your Relationships</h3>
              <p className="text-xs text-gray-600 mb-3">
                View and track your relationships with mentors
              </p>
              <Button
                variant="secondary"
                onClick={() => handleViewRelationships(sessions[0].id)}
                className="w-full text-sm"
              >
                View Relationships
              </Button>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4">
              <h3 className="text-sm font-semibold text-gray-700 mb-2">Philosophical Profile</h3>
              <p className="text-xs text-gray-600 mb-3">
                See your alignment with different traditions
              </p>
              <Button
                variant="secondary"
                onClick={() => handleViewProfile(sessions[0].id)}
                className="w-full text-sm"
              >
                View Profile
              </Button>
            </div>
          </div>
        )}

        {/* Phase 4: Journal and Insights Summary */}
        {selectedSessionId && (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 mb-6">
            <div className="bg-white rounded-lg shadow-md p-4 border-l-4 border-amber-400">
              <h3 className="text-sm font-semibold text-gray-700 mb-2">Journal</h3>
              <p className="text-xs text-gray-600 mb-2">
                {journalManager ? (
                  <>
                    {journalManager.getJournalState().totalEntries} entries
                    {journalManager.getJournalState().lastEntryDate && (
                      <span className="block mt-1">
                        Last entry: {new Date(journalManager.getJournalState().lastEntryDate!).toLocaleDateString()}
                      </span>
                    )}
                  </>
                ) : (
                  'Loading...'
                )}
              </p>
              <Button
                variant="secondary"
                onClick={() => navigate(`/journal/${selectedSessionId}`)}
                className="w-full text-sm mt-2"
              >
                View Journal
              </Button>
            </div>
            <div className="bg-white rounded-lg shadow-md p-4 border-l-4 border-blue-400">
              <h3 className="text-sm font-semibold text-gray-700 mb-2">Insights</h3>
              <p className="text-xs text-gray-600 mb-2">
                {insights.length} insight{insights.length !== 1 ? 's' : ''}
                {unviewedCount > 0 && (
                  <span className="block mt-1 text-blue-600 font-medium">
                    {unviewedCount} new
                  </span>
                )}
              </p>
              <Button
                variant="secondary"
                onClick={() => navigate(`/insights/${selectedSessionId}`)}
                className="w-full text-sm mt-2"
              >
                View Insights
              </Button>
            </div>
          </div>
        )}

        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Your Journeys</h3>

          {isLoading ? (
            <div className="flex justify-center py-8">
              <LoadingSpinner />
            </div>
          ) : sessions.length === 0 ? (
            <div className="text-center py-12">
              <p className="text-gray-600 mb-4">
                No journeys yet. Start your first journey to discover meaning.
              </p>
            </div>
          ) : (
            <div className="space-y-3">
              {sessions.map((session) => (
                <div
                  key={session.id}
                  className={`border border-gray-200 rounded-lg p-4 hover:bg-gray-50 transition-colors ${
                    selectedSessionId === session.id ? 'ring-2 ring-gray-400' : ''
                  }`}
                  onClick={() => setSelectedSessionId(session.id === selectedSessionId ? null : session.id)}
                >
                  <div className="flex justify-between items-start">
                    <div className="flex-1">
                      <h4 className="font-medium text-gray-900 mb-1">
                        {session.session_name}
                      </h4>
                      <p className="text-sm text-gray-500 mb-1">
                        Last played: {formatDate(session.last_played_at)}
                      </p>
                      {session.current_region_id && (
                        <p className="text-xs text-gray-400">
                          Region: {session.current_region_id}
                        </p>
                      )}
                    </div>
                    <div className="flex gap-2 ml-4">
                      <Button
                        variant="secondary"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleSelectMentor(session.id);
                        }}
                        className="text-xs"
                      >
                        Select Mentor
                      </Button>
                      <Button
                        variant="secondary"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleContinue(session.id);
                        }}
                      >
                        Continue
                      </Button>
                      <Button
                        variant="text"
                        onClick={(e) => {
                          e.stopPropagation();
                          handleDelete(session.id, e);
                        }}
                        disabled={deletingId === session.id}
                        isLoading={deletingId === session.id}
                      >
                        Delete
                      </Button>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <Button
          variant="primary"
          onClick={handleCreateSession}
          className="w-full"
          disabled={isLoading}
        >
          Start New Journey
        </Button>
      </main>
    </div>
  );
}

