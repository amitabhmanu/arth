import React, { useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useProfileStore } from '@/store/profileStore';
import { useWisdomTip } from '@/ui/components/common/WisdomProvider';
import { WisdomIcon } from '@/ui/components/common/WisdomIcon';
import { PhilosophicalProfileView } from '@/ui/components/profile/PhilosophicalProfileView';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';

export function ProfileScreen() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();
  const { loadProfile, getProfile, isLoading, error } = useProfileStore();
  
  // Wisdom tips
  const introTip = useWisdomTip('profile-intro');

  useEffect(() => {
    if (sessionId) {
      loadProfile(sessionId);
    }
  }, [sessionId]);

  // Auto-show intro tip on first visit
  useEffect(() => {
    if (introTip.shouldShow && introTip.tip && !introTip.isTipVisible('profile-intro')) {
      introTip.showTip('profile-intro', true);
    }
  }, [introTip]);

  const profile = getProfile();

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
        <h1 className="text-2xl font-bold text-gray-900">Philosophical Profile</h1>
        <div className="flex gap-2 items-center">
          <WisdomIcon tipId="profile-intro" position="top-right" />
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

      <main className="max-w-4xl mx-auto px-6 py-8">
        {error && <ErrorMessage message={error} onRetry={() => sessionId && loadProfile(sessionId)} />}

        {profile ? (
          <PhilosophicalProfileView profile={profile} />
        ) : (
          <div className="bg-white rounded-lg shadow-md p-8 text-center">
            <p className="text-gray-600 mb-4">
              Your philosophical profile will develop as you make choices and interact with mentors.
            </p>
            {sessionId && (
              <Button variant="primary" onClick={() => navigate(`/game/${sessionId}`)}>
                Start Conversation
              </Button>
            )}
          </div>
        )}
      </main>
    </div>
  );
}

