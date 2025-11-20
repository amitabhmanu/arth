import React, { useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useRelationshipStore } from '@/store/relationshipStore';
import { useWisdomTip } from '@/ui/components/common/WisdomProvider';
import { WisdomIcon } from '@/ui/components/common/WisdomIcon';
import { RelationshipCard } from '@/ui/components/relationships/RelationshipCard';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import { getMentors, getMentor, type Mentor } from '@/services/api/mentors';
import type { RelationshipData } from '@/types/relationships';

export function RelationshipScreen() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();
  const { loadRelationships, getAllRelationships, isLoading, error } = useRelationshipStore();

  const [mentors, setMentors] = React.useState<Map<string, Mentor>>(new Map());
  const [selectedMentorId, setSelectedMentorId] = React.useState<string | null>(null);
  
  // Wisdom tips
  const introTip = useWisdomTip('relationships-intro');

  useEffect(() => {
    if (sessionId) {
      loadData();
    }
  }, [sessionId]);

  // Auto-show intro tip on first visit
  useEffect(() => {
    if (introTip.shouldShow && introTip.tip && !introTip.isTipVisible('relationships-intro')) {
      introTip.showTip('relationships-intro', true);
    }
  }, [introTip]);

  const loadData = async () => {
    if (!sessionId) return;
    try {
      await loadRelationships(sessionId);
      const mentorsList = await getMentors();
      const mentorsMap = new Map(mentorsList.map((m) => [m.id, m]));
      setMentors(mentorsMap);
    } catch (err) {
      // Error handled by store
    }
  };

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
        <h1 className="text-2xl font-bold text-gray-900">Your Relationships</h1>
        <div className="flex gap-2 items-center">
          <WisdomIcon tipId="relationships-intro" position="top-right" />
          {sessionId && (
            <Button variant="secondary" onClick={() => navigate(`/game/${sessionId}`)}>
              Back to Game
            </Button>
          )}
          <Button variant="secondary" onClick={() => navigate('/menu')}>
            Main Menu
          </Button>
        </div>
      </header>

      <main className="max-w-6xl mx-auto px-6 py-8">
        {error && <ErrorMessage message={error} onRetry={loadData} />}

        {relationships.length === 0 ? (
          <div className="bg-white rounded-lg shadow-md p-8 text-center">
            <p className="text-gray-600 mb-4">
              You haven't met any mentors yet. Start a conversation to build relationships!
            </p>
            {sessionId && (
              <Button variant="primary" onClick={() => navigate(`/game/${sessionId}`)}>
                Start Conversation
              </Button>
            )}
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {relationships.map((relationship) => {
              const mentor = mentors.get(relationship.mentorId);
              return (
                <RelationshipCard
                  key={relationship.mentorId}
                  relationship={relationship}
                  mentor={mentor}
                  onViewDetails={() => setSelectedMentorId(relationship.mentorId)}
                />
              );
            })}
          </div>
        )}

        {selectedMentorId && mentors.has(selectedMentorId) && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
            <div className="bg-white rounded-lg shadow-xl max-w-2xl w-full max-h-[90vh] overflow-y-auto p-6">
              <div className="flex justify-between items-start mb-4">
                <h2 className="text-2xl font-bold text-gray-900">
                  {mentors.get(selectedMentorId)?.name}
                </h2>
                <button
                  onClick={() => setSelectedMentorId(null)}
                  className="text-gray-500 hover:text-gray-700"
                >
                  ×
                </button>
              </div>
              {(() => {
                const relationship = relationships.find((r) => r.mentorId === selectedMentorId);
                const mentor = mentors.get(selectedMentorId);
                return relationship ? (
                  <RelationshipCard relationship={relationship} mentor={mentor} />
                ) : null;
              })()}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

