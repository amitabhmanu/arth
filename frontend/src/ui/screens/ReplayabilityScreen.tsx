import React, { useEffect, useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { replayabilityApi, type ChallengeMode, type StartingPath, type NewGamePlusRequest, type ChallengeModeRequest, type PathSelectionRequest } from '@/services/api/replayability';
import { sessionsApi, type GameSession } from '@/services/api/sessions';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import { useToastStore } from '@/store/toastStore';
import './ReplayabilityScreen.css';

export function ReplayabilityScreen() {
  const navigate = useNavigate();
  const { showToast } = useToastStore();
  const [challengeModes, setChallengeModes] = useState<ChallengeMode[]>([]);
  const [startingPaths, setStartingPaths] = useState<StartingPath[]>([]);
  const [sessions, setSessions] = useState<Omit<GameSession, 'game_state'>[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [activeTab, setActiveTab] = useState<'ngplus' | 'challenge' | 'path'>('ngplus');
  const [selectedSourceSession, setSelectedSourceSession] = useState<string>('');
  const [selectedChallengeMode, setSelectedChallengeMode] = useState<string>('');
  const [selectedPath, setSelectedPath] = useState<string>('');
  const [sessionName, setSessionName] = useState('');
  const [isCreating, setIsCreating] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const [modes, paths, sessionList] = await Promise.all([
        replayabilityApi.getChallengeModes(),
        replayabilityApi.getStartingPaths(),
        sessionsApi.listSessions()
      ]);
      setChallengeModes(modes);
      setStartingPaths(paths);
      setSessions(sessionList);
    } catch (err: any) {
      setError(err.message || 'Failed to load replayability options');
    } finally {
      setIsLoading(false);
    }
  };

  const handleCreateNewGamePlus = async () => {
    if (!selectedSourceSession) {
      showToast('Please select a source session', 'error');
      return;
    }
    setIsCreating(true);
    try {
      const request: NewGamePlusRequest = {
        source_session_id: selectedSourceSession,
        session_name: sessionName || undefined,
        challenge_mode: selectedChallengeMode || undefined,
        selected_path: selectedPath || undefined
      };
      const result = await replayabilityApi.createNewGamePlus(request);
      showToast(result.message || 'New Game+ session created!', 'success');
      navigate(`/game/${result.session_id}`);
    } catch (err: any) {
      showToast(err.message || 'Failed to create New Game+ session', 'error');
    } finally {
      setIsCreating(false);
    }
  };

  const handleCreateChallengeMode = async () => {
    if (!selectedChallengeMode) {
      showToast('Please select a challenge mode', 'error');
      return;
    }
    setIsCreating(true);
    try {
      const request: ChallengeModeRequest = {
        challenge_mode: selectedChallengeMode,
        session_name: sessionName || undefined,
        selected_path: selectedPath || undefined
      };
      const result = await replayabilityApi.createChallengeModeSession(request);
      showToast('Challenge mode session created!', 'success');
      navigate(`/game/${result.session_id}`);
    } catch (err: any) {
      showToast(err.message || 'Failed to create challenge mode session', 'error');
    } finally {
      setIsCreating(false);
    }
  };

  const handleCreatePathSelected = async () => {
    if (!selectedPath) {
      showToast('Please select a starting path', 'error');
      return;
    }
    setIsCreating(true);
    try {
      const request: PathSelectionRequest = {
        selected_path: selectedPath,
        session_name: sessionName || undefined
      };
      const result = await replayabilityApi.createPathSelectedSession(request);
      showToast('Path-selected session created!', 'success');
      navigate(`/game/${result.session_id}`);
    } catch (err: any) {
      showToast(err.message || 'Failed to create path-selected session', 'error');
    } finally {
      setIsCreating(false);
    }
  };

  if (isLoading) {
    return (
      <div className="replayability-screen">
        <div className="replayability-loading">
          <LoadingSpinner size="lg" />
        </div>
      </div>
    );
  }

  return (
    <div className="replayability-screen">
      <header className="replayability-header">
        <Button variant="text" onClick={() => navigate('/menu')}>
          ← Back to Menu
        </Button>
        <h1 className="replayability-title">Replayability Options</h1>
      </header>

      {error && (
        <div className="replayability-error">
          <ErrorMessage message={error} />
        </div>
      )}

      <main className="replayability-main">
        <div className="replayability-tabs">
          <button
            className={`replayability-tab ${activeTab === 'ngplus' ? 'active' : ''}`}
            onClick={() => setActiveTab('ngplus')}
          >
            New Game+
          </button>
          <button
            className={`replayability-tab ${activeTab === 'challenge' ? 'active' : ''}`}
            onClick={() => setActiveTab('challenge')}
          >
            Challenge Modes
          </button>
          <button
            className={`replayability-tab ${activeTab === 'path' ? 'active' : ''}`}
            onClick={() => setActiveTab('path')}
          >
            Starting Paths
          </button>
        </div>

        <div className="replayability-content">
          {activeTab === 'ngplus' && (
            <div className="replayability-section">
              <h2>New Game+</h2>
              <p className="replayability-description">
                Start a new journey with bonuses from a completed game. Your achievements, memories, and progress carry forward.
              </p>
              <div className="replayability-form">
                <label>
                  Source Session
                  <select
                    value={selectedSourceSession}
                    onChange={(e) => setSelectedSourceSession(e.target.value)}
                    className="form-select"
                  >
                    <option value="">Select a completed session...</option>
                    {sessions.map((session) => (
                      <option key={session.id} value={session.id}>
                        {session.session_name} ({new Date(session.created_at).toLocaleDateString()})
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Challenge Mode (Optional)
                  <select
                    value={selectedChallengeMode}
                    onChange={(e) => setSelectedChallengeMode(e.target.value)}
                    className="form-select"
                  >
                    <option value="">None</option>
                    {challengeModes.map((mode) => (
                      <option key={mode.name.toLowerCase()} value={mode.name.toLowerCase()}>
                        {mode.name} - {mode.description}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Starting Path (Optional)
                  <select
                    value={selectedPath}
                    onChange={(e) => setSelectedPath(e.target.value)}
                    className="form-select"
                  >
                    <option value="">Default</option>
                    {startingPaths.map((path) => (
                      <option key={path.id} value={path.id}>
                        {path.name} - {path.description}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Session Name (Optional)
                  <input
                    type="text"
                    value={sessionName}
                    onChange={(e) => setSessionName(e.target.value)}
                    placeholder="Enter a name for this journey..."
                    className="form-input"
                  />
                </label>
                <Button
                  onClick={handleCreateNewGamePlus}
                  disabled={!selectedSourceSession || isCreating}
                  variant="primary"
                >
                  {isCreating ? 'Creating...' : 'Create New Game+'}
                </Button>
              </div>
            </div>
          )}

          {activeTab === 'challenge' && (
            <div className="replayability-section">
              <h2>Challenge Modes</h2>
              <p className="replayability-description">
                Start a new journey with special challenges and modifiers.
              </p>
              <div className="replayability-form">
                <label>
                  Challenge Mode
                  <select
                    value={selectedChallengeMode}
                    onChange={(e) => setSelectedChallengeMode(e.target.value)}
                    className="form-select"
                  >
                    <option value="">Select a challenge mode...</option>
                    {challengeModes.map((mode) => (
                      <option key={mode.name.toLowerCase()} value={mode.name.toLowerCase()}>
                        {mode.name} - {mode.description}
                      </option>
                    ))}
                  </select>
                </label>
                {selectedChallengeMode && (
                  <div className="challenge-mode-details">
                    {challengeModes.find(m => m.name.toLowerCase() === selectedChallengeMode) && (
                      <div className="challenge-mode-info">
                        <h3>{challengeModes.find(m => m.name.toLowerCase() === selectedChallengeMode)!.name}</h3>
                        <p>{challengeModes.find(m => m.name.toLowerCase() === selectedChallengeMode)!.description}</p>
                        <div className="challenge-mode-stats">
                          <div>Attention Points: {challengeModes.find(m => m.name.toLowerCase() === selectedChallengeMode)!.attention_points_multiplier}x</div>
                          {challengeModes.find(m => m.name.toLowerCase() === selectedChallengeMode)!.achievement_bonus && (
                            <div>Achievement Bonus: {challengeModes.find(m => m.name.toLowerCase() === selectedChallengeMode)!.achievement_bonus}x</div>
                          )}
                        </div>
                      </div>
                    )}
                  </div>
                )}
                <label>
                  Starting Path (Optional)
                  <select
                    value={selectedPath}
                    onChange={(e) => setSelectedPath(e.target.value)}
                    className="form-select"
                  >
                    <option value="">Default</option>
                    {startingPaths.map((path) => (
                      <option key={path.id} value={path.id}>
                        {path.name} - {path.description}
                      </option>
                    ))}
                  </select>
                </label>
                <label>
                  Session Name (Optional)
                  <input
                    type="text"
                    value={sessionName}
                    onChange={(e) => setSessionName(e.target.value)}
                    placeholder="Enter a name for this journey..."
                    className="form-input"
                  />
                </label>
                <Button
                  onClick={handleCreateChallengeMode}
                  disabled={!selectedChallengeMode || isCreating}
                  variant="primary"
                >
                  {isCreating ? 'Creating...' : 'Create Challenge Mode Session'}
                </Button>
              </div>
            </div>
          )}

          {activeTab === 'path' && (
            <div className="replayability-section">
              <h2>Starting Paths</h2>
              <p className="replayability-description">
                Begin your journey with a specific philosophical focus or starting point.
              </p>
              <div className="replayability-form">
                <label>
                  Starting Path
                  <select
                    value={selectedPath}
                    onChange={(e) => setSelectedPath(e.target.value)}
                    className="form-select"
                  >
                    <option value="">Select a starting path...</option>
                    {startingPaths.map((path) => (
                      <option key={path.id} value={path.id}>
                        {path.name} - {path.description}
                      </option>
                    ))}
                  </select>
                </label>
                {selectedPath && (
                  <div className="path-details">
                    {startingPaths.find(p => p.id === selectedPath) && (
                      <div className="path-info">
                        <h3>{startingPaths.find(p => p.id === selectedPath)!.name}</h3>
                        <p>{startingPaths.find(p => p.id === selectedPath)!.description}</p>
                        {startingPaths.find(p => p.id === selectedPath)!.starting_region && (
                          <div>Starting Region: {startingPaths.find(p => p.id === selectedPath)!.starting_region}</div>
                        )}
                        {startingPaths.find(p => p.id === selectedPath)!.starting_mentor && (
                          <div>Starting Mentor: {startingPaths.find(p => p.id === selectedPath)!.starting_mentor}</div>
                        )}
                      </div>
                    )}
                  </div>
                )}
                <label>
                  Session Name (Optional)
                  <input
                    type="text"
                    value={sessionName}
                    onChange={(e) => setSessionName(e.target.value)}
                    placeholder="Enter a name for this journey..."
                    className="form-input"
                  />
                </label>
                <Button
                  onClick={handleCreatePathSelected}
                  disabled={!selectedPath || isCreating}
                  variant="primary"
                >
                  {isCreating ? 'Creating...' : 'Create Path-Selected Session'}
                </Button>
              </div>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

