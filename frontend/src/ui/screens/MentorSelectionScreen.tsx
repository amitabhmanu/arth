import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useRelationshipStore } from '@/store/relationshipStore';
import { MentorCard } from '@/ui/components/relationships/MentorCard';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import { getMentors, getMentor, type Mentor, type MentorDetail } from '@/services/api/mentors';
import { dialogueApi } from '@/services/api/dialogue';
import { useGameStore } from '@/store/gameStore';

export function MentorSelectionScreen() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();
  const { currentSession, gameState } = useGameStore();
  const { loadRelationships, getAllRelationships } = useRelationshipStore();

  const [mentors, setMentors] = useState<Mentor[]>([]);
  const [selectedMentor, setSelectedMentor] = useState<MentorDetail | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isStarting, setIsStarting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (sessionId) {
      loadData();
    }
  }, [sessionId]);

  const loadData = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const [mentorsData, relationships] = await Promise.all([
        getMentors(),
        sessionId ? loadRelationships(sessionId).then(() => getAllRelationships()) : Promise.resolve([]),
      ]);
      setMentors(mentorsData);
    } catch (err: any) {
      setError(err.message || 'Failed to load mentors');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSelectMentor = async (mentor: Mentor) => {
    if (!sessionId) return;

    setIsStarting(true);
    setError(null);
    try {
      // Start dialogue with selected mentor
      await dialogueApi.start({
        session_id: sessionId,
        mentor_id: mentor.id,
        context: 'first_meeting',
      });

      // Navigate to game screen
      navigate(`/game/${sessionId}`);
    } catch (err: any) {
      setError(err.message || 'Failed to start dialogue');
      setIsStarting(false);
    }
  };

  const handleViewDetails = async (mentorId: string) => {
    try {
      const details = await getMentor(mentorId);
      setSelectedMentor(details);
    } catch (err: any) {
      setError(err.message || 'Failed to load mentor details');
    }
  };

  const currentMentorId = gameState?.getCurrentMentor() || currentSession?.current_mentor_id;
  const relationships = getAllRelationships();

  if (isLoading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="bg-white border-b border-gray-200 px-6 py-4 flex justify-between items-center">
        <h1 className="text-2xl font-bold text-gray-900">Select a Mentor</h1>
        <Button variant="secondary" onClick={() => navigate(`/menu`)}>
          Back to Menu
        </Button>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-8">
        {error && <ErrorMessage message={error} onRetry={loadData} />}

        <div className="mb-6">
          <p className="text-gray-700">
            Choose a mentor to begin or continue your philosophical journey.
          </p>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {mentors.map((mentor) => {
            const relationship = relationships.find((r) => r.mentorId === mentor.id);
            const isCurrentMentor = mentor.id === currentMentorId;

            return (
              <MentorCard
                key={mentor.id}
                mentor={mentor}
                relationship={relationship}
                isCurrentMentor={isCurrentMentor}
                onSelect={() => handleSelectMentor(mentor)}
                onViewDetails={() => handleViewDetails(mentor.id)}
              />
            );
          })}
        </div>

        {selectedMentor && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
            <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto p-6">
              <div className="flex justify-between items-start mb-4">
                <h2 className="text-2xl font-bold text-gray-900">{selectedMentor.name}</h2>
                <button
                  onClick={() => setSelectedMentor(null)}
                  className="text-gray-500 hover:text-gray-700"
                >
                  ×
                </button>
              </div>
              <p className="text-lg text-gray-600 mb-4">{selectedMentor.title}</p>
              <p className="text-gray-700 mb-6">{selectedMentor.description}</p>

              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Core Beliefs</h3>
                <ul className="list-disc list-inside space-y-1 text-gray-700">
                  {selectedMentor.core_beliefs.map((belief, idx) => (
                    <li key={idx}>{belief}</li>
                  ))}
                </ul>
              </div>

              <div className="mb-6">
                <h3 className="text-lg font-semibold text-gray-900 mb-2">Traits</h3>
                <div className="flex flex-wrap gap-2">
                  {selectedMentor.traits.map((trait, idx) => (
                    <span
                      key={idx}
                      className="px-3 py-1 bg-gray-100 text-gray-700 rounded-full text-sm"
                    >
                      {trait}
                    </span>
                  ))}
                </div>
              </div>

              <Button
                variant="primary"
                onClick={() => {
                  setSelectedMentor(null);
                  handleSelectMentor(selectedMentor);
                }}
                isLoading={isStarting}
                className="w-full"
              >
                Start Conversation
              </Button>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

