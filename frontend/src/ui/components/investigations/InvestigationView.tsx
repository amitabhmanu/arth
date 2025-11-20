import { useState, useEffect } from 'react';
import type { PhilosophicalInvestigation } from '@/types/investigations';
import { InvestigationEngine } from '@/core/investigations/InvestigationEngine';
import { useInvestigationStore } from '@/store/investigationStore';
import { getMentors, type Mentor } from '@/services/api/mentors';
import { synthesisApi } from '@/services/api/synthesis';
import { investigationsApi } from '@/services/api/investigations';
import { useToastStore } from '@/store/toastStore';

interface InvestigationViewProps {
  sessionId: string;
  investigation: PhilosophicalInvestigation;
  onClose?: () => void;
}

export function InvestigationView({ sessionId, investigation, onClose }: InvestigationViewProps) {
  const [playerResponse, setPlayerResponse] = useState('');
  const [showMentorPerspectives, setShowMentorPerspectives] = useState(false);
  const [viewedMentors, setViewedMentors] = useState<Set<string>>(new Set());
  const [mentors, setMentors] = useState<Mentor[]>([]);
  const [discoveryHistory, setDiscoveryHistory] = useState<any>(null);
  const [showDiscoveryHistory, setShowDiscoveryHistory] = useState(false);
  
  const { progressInvestigation, getMentorPerspectives } = useInvestigationStore();
  const { showToast } = useToastStore();
  const engine = new InvestigationEngine();

  useEffect(() => {
    // Load mentors on component mount
    getMentors().then(setMentors).catch(() => {
      // Silently fail - mentors are optional for display
    });
    // Load discovery history
    loadDiscoveryHistory();
  }, [sessionId, investigation.investigation_id]);

  const loadDiscoveryHistory = async () => {
    try {
      const history = await investigationsApi.getDiscoveryHistory(sessionId, investigation.investigation_id);
      setDiscoveryHistory(history);
    } catch (err) {
      console.error('Failed to load discovery history:', err);
    }
  };

  const currentStage = engine.getCurrentStageData(investigation);
  const progress = engine.getProgressPercentage(investigation);
  const isComplete = engine.isInvestigationComplete(investigation);

  if (!currentStage) {
    return (
      <div className="p-6 bg-white rounded-lg shadow-lg">
        <p>Loading investigation stage...</p>
      </div>
    );
  }

  const handleProgress = async () => {
    if (!playerResponse.trim()) {
      return;
    }

    const mentorIds = Array.from(viewedMentors);
    const updatedInvestigation = await progressInvestigation(
      sessionId,
      investigation.investigation_id,
      investigation.current_stage,
      playerResponse,
      mentorIds.length > 0 ? mentorIds : undefined
    );

    // Check for paradox crisis trigger after investigation completion
    if (updatedInvestigation?.completed_at) {
      try {
        const result = await synthesisApi.checkParadoxTrigger(
          sessionId,
          investigation.investigation_id
        );
        if (result.should_trigger) {
          showToast('A philosophical crisis has emerged from your investigation', 'info');
        }
      } catch (error) {
        // Silently fail - crisis check is optional
        console.error('Failed to check paradox crisis trigger:', error);
      }
    }
  };

  const handleViewMentorPerspective = (mentorId: string) => {
    setViewedMentors((prev) => new Set([...prev, mentorId]));
    setShowMentorPerspectives(true);
  };

  const mentorPerspectives = engine.getAllMentorPerspectives(currentStage);

  return (
    <div className="p-6 bg-white rounded-lg shadow-lg max-w-4xl mx-auto">
      <div className="mb-4">
        <div className="flex justify-between items-center mb-2">
          <h2 className="text-2xl font-bold text-gray-800">{investigation.title}</h2>
          {onClose && (
            <button
              onClick={onClose}
              className="text-gray-500 hover:text-gray-700"
            >
              ×
            </button>
          )}
        </div>
        <p className="text-sm text-gray-600 mb-2">
          {investigation.category} • {investigation.challenge_type}
        </p>
        <div className="w-full bg-gray-200 rounded-full h-2 mb-4">
          <div
            className="bg-blue-600 h-2 rounded-full transition-all"
            style={{ width: `${progress}%` }}
          />
        </div>
        <p className="text-xs text-gray-500">Stage {investigation.current_stage} of {investigation.total_stages}</p>
      </div>

      {isComplete ? (
        <div className="text-center py-8">
          <p className="text-lg text-gray-700 mb-4">Investigation Complete</p>
          <p className="text-gray-600">You've completed this philosophical investigation.</p>
        </div>
      ) : (
        <>
          <div className="mb-6">
            <h3 className="text-lg font-semibold mb-3 text-gray-800">The Situation</h3>
            <p className="text-gray-700 whitespace-pre-wrap">{currentStage.situation}</p>
          </div>

          <div className="mb-6">
            <h3 className="text-lg font-semibold mb-3 text-gray-800">Questions to Consider</h3>
            <ul className="list-disc list-inside space-y-2 text-gray-700">
              {currentStage.questions.map((question, idx) => (
                <li key={idx}>{question}</li>
              ))}
            </ul>
          </div>

          {discoveryHistory && discoveryHistory.discovery_history.length > 0 && (
            <div className="mb-6">
              <button
                onClick={() => setShowDiscoveryHistory(!showDiscoveryHistory)}
                className="text-blue-600 hover:text-blue-800 underline"
              >
                {showDiscoveryHistory ? 'Hide' : 'Show'} Discovery History
              </button>
              {showDiscoveryHistory && (
                <div className="mt-4 p-4 bg-gray-50 rounded-lg">
                  <h4 className="font-semibold mb-2">How you discovered this investigation:</h4>
                  <div className="space-y-2">
                    {discoveryHistory.discovery_history.map((entry: any, idx: number) => (
                      <div key={idx} className="text-sm text-gray-700">
                        <span className="font-medium">{entry.discovery_type}</span>
                        {entry.hint_level && (
                          <span className="ml-2 text-gray-500">({entry.hint_level} hint)</span>
                        )}
                        <span className="ml-2 text-gray-500">
                          {new Date(entry.created_at).toLocaleDateString()}
                        </span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}

          <div className="mb-6">
            <button
              onClick={() => setShowMentorPerspectives(!showMentorPerspectives)}
              className="text-blue-600 hover:text-blue-800 underline"
            >
              {showMentorPerspectives ? 'Hide' : 'Show'} Mentor Perspectives
            </button>
            
            {showMentorPerspectives && (
              <div className="mt-4 space-y-4">
                {Object.entries(mentorPerspectives).map(([mentorId, perspective]) => {
                  const mentor = mentors.find((m) => m.id === mentorId);
                  const isViewed = viewedMentors.has(mentorId);
                  
                  return (
                    <div
                      key={mentorId}
                      className={`p-4 rounded-lg border-2 ${
                        isViewed ? 'border-blue-500 bg-blue-50' : 'border-gray-200 bg-gray-50'
                      }`}
                    >
                      <div className="flex justify-between items-start mb-2">
                        <h4 className="font-semibold text-gray-800">
                          {mentor?.name || mentor?.title || mentorId}
                        </h4>
                        {!isViewed && (
                          <button
                            onClick={() => handleViewMentorPerspective(mentorId)}
                            className="text-xs text-blue-600 hover:text-blue-800"
                          >
                            Mark as viewed
                          </button>
                        )}
                      </div>
                      <p className="text-gray-700 italic">{perspective}</p>
                    </div>
                  );
                })}
              </div>
            )}
          </div>

          <div className="mb-6">
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Your Response
            </label>
            <textarea
              value={playerResponse}
              onChange={(e) => setPlayerResponse(e.target.value)}
              placeholder="Reflect on the questions and situation..."
              className="w-full p-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-blue-500"
              rows={6}
            />
          </div>

          <div className="flex justify-end space-x-4">
            <button
              onClick={handleProgress}
              disabled={!playerResponse.trim()}
              className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-300 disabled:cursor-not-allowed"
            >
              Continue
            </button>
          </div>
        </>
      )}
    </div>
  );
}

