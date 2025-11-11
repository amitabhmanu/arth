import React, { useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useGameStore } from '@/store/gameStore';
import { useDialogueStore } from '@/store/dialogueStore';
import { DialogueView } from '@/ui/components/dialogue/DialogueView';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';

export function GameScreen() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();
  const { currentSession, gameState, loadSession, saveSession, isLoading, error, isAutoSaving, lastSavedAt } = useGameStore();
  const { clearHistory } = useDialogueStore();

  useEffect(() => {
    if (sessionId && !currentSession) {
      loadSession(sessionId);
    }
  }, [sessionId, currentSession, loadSession]);

  const handleSave = async () => {
    try {
      await saveSession();
      // Show success message (you could replace alert with a toast notification)
      alert('Game saved successfully!');
    } catch (err) {
      // Error is handled by store and displayed via error state
      // Could show error toast here if desired
    }
  };

  const handleBack = () => {
    navigate('/menu');
  };

  const handleMenu = () => {
    navigate('/menu');
  };

  if (isLoading && !currentSession) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  if (error && !currentSession) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <ErrorMessage message={error} />
      </div>
    );
  }

  if (!currentSession || !gameState) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <p>Session not found</p>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex justify-between items-center">
        <div className="flex items-center gap-4">
          <Button variant="text" onClick={handleBack}>
            ← Back
          </Button>
          <h1 className="text-xl font-semibold text-gray-900">
            {currentSession.session_name}
          </h1>
        </div>
        <div className="flex items-center gap-3">
          {sessionId && (
            <>
              <Button
                variant="text"
                onClick={() => navigate(`/mentors/${sessionId}`)}
                className="text-sm"
              >
                Switch Mentor
              </Button>
              <Button
                variant="text"
                onClick={() => navigate(`/relationships/${sessionId}`)}
                className="text-sm"
              >
                Relationships
              </Button>
              <Button
                variant="text"
                onClick={() => navigate(`/profile/${sessionId}`)}
                className="text-sm"
              >
                Profile
              </Button>
            </>
          )}
          {isAutoSaving && (
            <span className="text-xs text-gray-500">Auto-saving...</span>
          )}
          {!isAutoSaving && lastSavedAt && (
            <span className="text-xs text-gray-400">
              Saved {new Date(lastSavedAt).toLocaleTimeString()}
            </span>
          )}
          <Button variant="secondary" onClick={handleSave} disabled={isLoading}>
            {isLoading ? 'Saving...' : 'Save'}
          </Button>
          <Button variant="text" onClick={handleMenu}>Menu</Button>
        </div>
      </header>

      <main className="flex-1 overflow-hidden">
        <DialogueView sessionId={currentSession.id} />
      </main>
    </div>
  );
}

