import React, { useEffect, useState } from 'react';
import { useParams, useNavigate, useSearchParams } from 'react-router-dom';
import { useViewpointStore } from '@/store/viewpointStore';
import { useRelationshipStore } from '@/store/relationshipStore';
import { useGameStore } from '@/store/gameStore';
import { getMentors, type Mentor } from '@/services/api/mentors';
import { dialogueApi } from '@/services/api/dialogue';
import { MentorSelector } from '@/ui/components/viewpoints/MentorSelector';
import { PerspectiveCard } from '@/ui/components/viewpoints/PerspectiveCard';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';

export function ViewpointsScreen() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const [searchParams] = useSearchParams();
  const navigate = useNavigate();
  
  const { currentSession, gameState } = useGameStore();
  const { perspectives, isLoading, error, loadPerspectives, clearPerspectives, topic } = useViewpointStore();
  const { loadRelationships, getAllRelationships } = useRelationshipStore();
  
  const [mentors, setMentors] = useState<Mentor[]>([]);
  const [selectedMentorIds, setSelectedMentorIds] = useState<string[]>([]);
  const [isLoadingMentors, setIsLoadingMentors] = useState(true);
  const [topicInput, setTopicInput] = useState('');
  const [localError, setLocalError] = useState<string | null>(null);
  
  // Get topic and current mentor from URL params
  const topicParam = searchParams.get('topic') || '';
  const currentMentorId = searchParams.get('currentMentor') || 
                          gameState?.getCurrentMentor() || 
                          currentSession?.current_mentor_id || 
                          null;

  // Initialize topic input from URL param
  useEffect(() => {
    if (topicParam) {
      setTopicInput(topicParam);
    }
  }, [topicParam]);

  useEffect(() => {
    if (sessionId) {
      loadData();
    }
  }, [sessionId]);

  const loadData = async () => {
    setIsLoadingMentors(true);
    try {
      const [mentorsData, relationships] = await Promise.all([
        getMentors(),
        sessionId ? loadRelationships(sessionId).then(() => getAllRelationships()) : Promise.resolve([]),
      ]);
      setMentors(mentorsData);
    } catch (err: any) {
      console.error('Failed to load mentors:', err);
    } finally {
      setIsLoadingMentors(false);
    }
  };

  const handleLoadPerspectives = async () => {
    if (!sessionId || selectedMentorIds.length === 0) {
      return;
    }

    const topicToUse = topicInput.trim() || topicParam;
    if (!topicToUse) {
      setLocalError('Please enter a topic or question');
      return;
    }
    
    setLocalError(null);

    await loadPerspectives(
      sessionId,
      topicToUse,
      selectedMentorIds,
      currentMentorId || undefined
    );
  };

  const handleContinueWithMentor = async (mentorId: string) => {
    if (!sessionId) return;

    if (mentorId === currentMentorId) {
      // Navigate back to game screen (current mentor)
      navigate(`/game/${sessionId}`);
    } else {
      // Start dialogue with new mentor
      try {
        await dialogueApi.start({
          session_id: sessionId,
          mentor_id: mentorId,
          context: 'viewpoint_selected',
        });
        navigate(`/game/${sessionId}`);
      } catch (err: any) {
        console.error('Failed to start dialogue with mentor:', err);
        // Still navigate to game screen
        navigate(`/game/${sessionId}`);
      }
    }
  };

  const handleBackToDialogue = () => {
    if (sessionId) {
      navigate(`/game/${sessionId}`);
    }
  };

  if (isLoadingMentors) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-50">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Button variant="text" onClick={handleBackToDialogue}>
              ← Back to Dialogue
            </Button>
            <h1 className="text-2xl font-bold text-gray-900">Multiple Perspectives</h1>
          </div>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-8">
        {/* Topic Display/Input */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <h2 className="text-lg font-semibold text-gray-800 mb-2">Topic or Question</h2>
          {topicParam ? (
            <p className="text-gray-700 text-lg">{topicParam}</p>
          ) : (
            <div>
              <textarea
                value={topicInput}
                onChange={(e) => setTopicInput(e.target.value)}
                placeholder="Enter the topic or question you want to explore from multiple perspectives..."
                className="w-full px-4 py-3 border-2 border-gray-300 rounded-lg focus:ring-2 focus:ring-blue-500 focus:border-transparent resize-none"
                rows={3}
              />
              <p className="text-sm text-gray-500 mt-2">
                What would you like to explore from different philosophical perspectives?
              </p>
            </div>
          )}
        </div>

        {/* Error Display */}
        {(error || localError) && (
          <div className="mb-6">
            <ErrorMessage message={error || localError || 'An error occurred'} />
          </div>
        )}

        {/* Mentor Selection */}
        {perspectives.length === 0 && (
          <div className="bg-white rounded-lg shadow-md p-6 mb-6">
            <MentorSelector
              mentors={mentors}
              selectedMentorIds={selectedMentorIds}
              onSelectionChange={setSelectedMentorIds}
              relationships={getAllRelationships()}
            />
            <div className="mt-6 flex justify-end">
              <Button
                onClick={handleLoadPerspectives}
                disabled={selectedMentorIds.length === 0 || (!topicInput.trim() && !topicParam) || isLoading}
                isLoading={isLoading}
              >
                Load Perspectives
              </Button>
            </div>
          </div>
        )}

        {/* Loading State */}
        {isLoading && (
          <div className="flex justify-center py-12">
            <LoadingSpinner size="lg" />
            <p className="ml-4 text-gray-600">Generating perspectives...</p>
          </div>
        )}

        {/* Perspectives Display */}
        {perspectives.length > 0 && (
          <div className="space-y-6">
            <div className="flex items-center justify-between">
              <h2 className="text-xl font-semibold text-gray-800">
                Perspectives ({perspectives.length})
              </h2>
              <Button
                variant="secondary"
                onClick={() => {
                  clearPerspectives();
                  setSelectedMentorIds([]);
                }}
              >
                Select Different Mentors
              </Button>
            </div>
            {perspectives.map((perspective) => (
              <PerspectiveCard
                key={perspective.mentor_id}
                perspective={perspective}
                onContinue={handleContinueWithMentor}
                isCurrentMentor={perspective.mentor_id === currentMentorId}
              />
            ))}
          </div>
        )}

        {/* Back to Current Mentor Button */}
        {perspectives.length > 0 && currentMentorId && (
          <div className="mt-6 flex justify-center">
            <Button variant="secondary" onClick={handleBackToDialogue}>
              Back to Current Mentor
            </Button>
          </div>
        )}
      </main>
    </div>
  );
}

