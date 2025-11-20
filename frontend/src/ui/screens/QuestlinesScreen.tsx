import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useQuestlineStore } from '@/store/questlineStore';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import type { Questline, QuestlineBeat } from '@/services/api/questlines';
import './QuestlinesScreen.css';

export function QuestlinesScreen() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();
  const { questlines, currentBeat, isLoading, error, loadQuestlines, loadQuestlineBeat } = useQuestlineStore();
  const [filter, setFilter] = useState<{ type?: string; mentorId?: string; regionId?: string }>({});
  const [selectedQuestline, setSelectedQuestline] = useState<Questline | null>(null);
  const [loadingBeat, setLoadingBeat] = useState(false);

  useEffect(() => {
    if (sessionId) {
      loadQuestlines(sessionId, {
        mentorId: filter.mentorId,
        regionId: filter.regionId
      });
    }
  }, [sessionId, loadQuestlines, filter]);

  const handleQuestlineClick = async (questline: Questline) => {
    if (!sessionId) return;
    
    setSelectedQuestline(questline);
    setLoadingBeat(true);
    try {
      await loadQuestlineBeat(
        sessionId,
        questline.id,
        undefined, // Let the API determine the first beat
        questline.questline_type,
        questline.mentor_id,
        questline.region_id
      );
    } catch (err) {
      console.error('Failed to load questline beat:', err);
    } finally {
      setLoadingBeat(false);
    }
  };

  const groupedQuestlines = questlines.reduce((acc, ql) => {
    const type = ql.questline_type;
    if (!acc[type]) {
      acc[type] = [];
    }
    acc[type].push(ql);
    return acc;
  }, {} as Record<string, typeof questlines>);

  if (isLoading && questlines.length === 0) {
    return (
      <div className="questlines-screen">
        <div className="questlines-screen-loading">
          <LoadingSpinner size="lg" />
        </div>
      </div>
    );
  }

  return (
    <div className="questlines-screen">
      <header className="questlines-screen-header">
        <div className="questlines-screen-header-content">
          <Button variant="text" onClick={() => navigate(`/game/${sessionId}`)}>
            ← Back to Game
          </Button>
          <h1 className="questlines-screen-title">Questlines</h1>
        </div>
        <div className="questlines-screen-filters">
          <select
            value={filter.type || ''}
            onChange={(e) => setFilter({ ...filter, type: e.target.value || undefined })}
            className="questlines-screen-filter"
          >
            <option value="">All Types</option>
            <option value="mentor">Mentor</option>
            <option value="regional">Regional</option>
            <option value="multi_mentor">Multi-Mentor</option>
          </select>
        </div>
      </header>

      {error && (
        <div className="questlines-screen-error">
          <ErrorMessage message={error} />
        </div>
      )}

      <main className="questlines-screen-main">
        {selectedQuestline ? (
          <div className="questline-detail-view">
            <div className="questline-detail-header">
              <Button variant="text" onClick={() => setSelectedQuestline(null)}>
                ← Back to List
              </Button>
              <h2 className="questline-detail-title">{selectedQuestline.name || selectedQuestline.title}</h2>
            </div>
            
            <div className="questline-detail-content">
              <div className="questline-detail-section">
                <h3 className="questline-detail-section-title">Description</h3>
                <p className="questline-detail-description">{selectedQuestline.description}</p>
              </div>

              {selectedQuestline.relationship_level_required && (
                <div className="questline-detail-section">
                  <h3 className="questline-detail-section-title">Requirements</h3>
                  <p className="questline-detail-requirement">
                    Relationship Level: {selectedQuestline.relationship_level_required}
                  </p>
                </div>
              )}

              {loadingBeat ? (
                <div className="questline-detail-loading">
                  <LoadingSpinner size="small" />
                  <p>Loading questline details...</p>
                </div>
              ) : currentBeat ? (
                <div className="questline-detail-section">
                  <h3 className="questline-detail-section-title">Current Beat</h3>
                  <div className="questline-beat-view">
                    {currentBeat.title && (
                      <h4 className="questline-beat-title">{currentBeat.title}</h4>
                    )}
                    {currentBeat.description && (
                      <p className="questline-beat-description">{currentBeat.description}</p>
                    )}
                    {currentBeat.dialogue && (
                      <div className="questline-beat-dialogue">
                        <p className="questline-beat-dialogue-text">{currentBeat.dialogue}</p>
                      </div>
                    )}
                    {currentBeat.choices && currentBeat.choices.length > 0 && (
                      <div className="questline-beat-choices">
                        <h5 className="questline-beat-choices-title">Choices:</h5>
                        <ul className="questline-beat-choices-list">
                          {currentBeat.choices.map((choice) => (
                            <li key={choice.id} className="questline-beat-choice">
                              {choice.text}
                            </li>
                          ))}
                        </ul>
                      </div>
                    )}
                    {!currentBeat.dialogue && !currentBeat.title && !currentBeat.description && (
                      <p className="questline-detail-no-beat">
                        Beat loaded but no content available. This beat may need to be activated through dialogue.
                      </p>
                    )}
                  </div>
                </div>
              ) : (
                <div className="questline-detail-section">
                  <p className="questline-detail-no-beat">
                    No beat information available. This questline may need to be started through dialogue.
                  </p>
                </div>
              )}

              {selectedQuestline.beats && selectedQuestline.beats.length > 0 && (
                <div className="questline-detail-section">
                  <h3 className="questline-detail-section-title">Beats Overview</h3>
                  <ul className="questline-beats-overview">
                    {selectedQuestline.beats.map((beat) => (
                      <li key={beat.id} className="questline-beat-overview-item">
                        <span className="questline-beat-overview-title">{beat.title}</span>
                        {beat.description && (
                          <span className="questline-beat-overview-description">
                            {beat.description.substring(0, 100)}{beat.description.length > 100 ? '...' : ''}
                          </span>
                        )}
                      </li>
                    ))}
                  </ul>
                </div>
              )}
            </div>
          </div>
        ) : questlines.length === 0 ? (
          <div className="questlines-screen-empty">
            <div className="text-center">
              <div className="text-6xl mb-4" aria-hidden="true">📜</div>
              <h3 className="text-xl font-semibold text-gray-900 mb-2">No questlines available yet</h3>
              <p className="text-gray-600 mb-4 max-w-2xl mx-auto">
                Questlines are narrative sequences that unfold as you build relationships with mentors, explore regions, and progress through your philosophical journey.
              </p>
              <div className="bg-indigo-50 border border-indigo-200 rounded-lg p-4 max-w-2xl mx-auto text-left">
                <h4 className="font-semibold text-indigo-900 mb-2 flex items-center gap-2">
                  <span>💡</span> How to unlock questlines:
                </h4>
                <ul className="list-disc list-inside space-y-2 text-sm text-indigo-800">
                  <li><strong>Build relationships</strong> with mentors through dialogue—higher relationship levels unlock more questlines</li>
                  <li><strong>Explore regions</strong> to discover regional questlines specific to different areas</li>
                  <li><strong>Engage with multiple mentors</strong> to unlock multi-mentor questlines that explore philosophical intersections</li>
                  <li><strong>Progress through dialogue</strong> and make meaningful choices to trigger new questlines</li>
                  <li>Questlines will appear here as they become available based on your journey</li>
                </ul>
              </div>
            </div>
          </div>
        ) : (
          <div className="questlines-screen-content">
            {Object.entries(groupedQuestlines).map(([type, typeQuestlines]) => (
              <div key={type} className="questlines-screen-group">
                <h2 className="questlines-screen-group-title">
                  {type === 'mentor' ? 'Mentor Questlines' : 
                   type === 'regional' ? 'Regional Questlines' : 
                   'Multi-Mentor Questlines'}
                </h2>
                <div className="questlines-screen-grid">
                  {typeQuestlines.map((questline) => (
                    <div 
                      key={questline.id} 
                      className="questline-card"
                      onClick={() => handleQuestlineClick(questline)}
                      onKeyDown={(e) => {
                        if (e.key === 'Enter' || e.key === ' ') {
                          e.preventDefault();
                          handleQuestlineClick(questline);
                        }
                      }}
                      role="button"
                      tabIndex={0}
                      aria-label={`View questline: ${questline.name || questline.title}`}
                    >
                      <div className="questline-card-header">
                        <h3 className="questline-card-title">{questline.name || questline.title}</h3>
                        <span className="questline-card-type">{type}</span>
                      </div>
                      <p className="questline-card-description">{questline.description}</p>
                      {questline.relationship_level_required && (
                        <div className="questline-card-requirement">
                          Requires relationship level: {questline.relationship_level_required}
                        </div>
                      )}
                      {questline.beats && questline.beats.length > 0 && (
                        <div className="questline-card-beats">
                          <span className="questline-card-beats-label">
                            {questline.beats.length} beat{questline.beats.length !== 1 ? 's' : ''}
                          </span>
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        )}
      </main>
    </div>
  );
}


