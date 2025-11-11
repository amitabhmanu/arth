import React, { useEffect, useState, useRef } from 'react';
import { useDialogueStore } from '@/store/dialogueStore';
import { useGameStore } from '@/store/gameStore';
import { useRelationshipStore } from '@/store/relationshipStore';
import { useProfileStore } from '@/store/profileStore';
import { dialogueApi } from '@/services/api/dialogue';
import { getMentor, type MentorDetail } from '@/services/api/mentors';
import { DialogueHistory } from './DialogueHistory';
import { MentorAvatar } from './MentorAvatar';
import { PlayerInput } from './PlayerInput';
import { RelationshipUpdateIndicator } from '@/ui/components/relationships/RelationshipUpdateIndicator';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';

interface DialogueViewProps {
  sessionId: string;
}

export function DialogueView({ sessionId }: DialogueViewProps) {
  const { currentMessage, dialogueHistory, setCurrentMessage, addMessage, updateMessage, setLoading, setError, error, isLoading } = useDialogueStore();
  const { gameState, currentSession, loadSession, autoSave } = useGameStore();
  const { loadRelationships } = useRelationshipStore();
  const { loadProfile } = useProfileStore();
  const [hasStarted, setHasStarted] = useState(false);
  
  // Get current mentor from session or game state, default to null
  const getCurrentMentor = (): string | null => {
    return currentSession?.current_mentor_id || gameState?.getCurrentMentor() || null;
  };
  
  const [currentMentor, setCurrentMentor] = useState<string | null>(getCurrentMentor());
  const [mentorDetails, setMentorDetails] = useState<MentorDetail | null>(null);
  
  // Update currentMentor when session or gameState changes
  useEffect(() => {
    const mentor = getCurrentMentor();
    if (mentor && mentor !== currentMentor) {
      setCurrentMentor(mentor);
    }
  }, [currentSession?.current_mentor_id, gameState?.getCurrentMentor()]);
  
  // Load mentor details when currentMentor changes
  useEffect(() => {
    if (currentMentor) {
      getMentor(currentMentor).then(setMentorDetails).catch(() => {
        // Silently fail if mentor details can't be loaded
      });
    }
  }, [currentMentor]);
  
  // Reload session when component mounts to ensure we have latest data
  useEffect(() => {
    if (sessionId) {
      loadSession(sessionId).then(() => {
        const mentor = getCurrentMentor();
        if (mentor && mentor !== currentMentor) {
          setCurrentMentor(mentor);
        }
      });
    }
  }, [sessionId]);
  const [isLoadingMoreOptions, setIsLoadingMoreOptions] = useState(false);
  const [allOptions, setAllOptions] = useState<Array<{ id: string; type: string; text: string; description?: string }>>([]);
  const [relationshipUpdate, setRelationshipUpdate] = useState<{
    understanding_delta: number;
    trust_delta: number;
    impact_delta: number;
    level_changed: boolean;
  } | null>(null);
  const autoSaveTimeoutRef = useRef<NodeJS.Timeout | null>(null);
  
  // Sync allOptions when currentMessage changes
  useEffect(() => {
    if (currentMessage?.options) {
      setAllOptions(currentMessage.options);
    }
  }, [currentMessage]);

  // Cleanup auto-save timeout on unmount
  useEffect(() => {
    return () => {
      if (autoSaveTimeoutRef.current) {
        clearTimeout(autoSaveTimeoutRef.current);
      }
    };
  }, []);

  const loadHistory = async () => {
    if (!currentMentor) return;
    try {
      const history = await dialogueApi.getHistory(sessionId, currentMentor);
      // Convert history items to DialogueMessage format
      // This will be implemented when we have the full dialogue flow
    } catch (err: any) {
      setError(err.message || 'Failed to load dialogue history');
    }
  };

  useEffect(() => {
    // Load dialogue history when component mounts or currentMentor changes
    if (currentMentor) {
      loadHistory();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sessionId, currentMentor]);

  const handleStartDialogue = async () => {
    if (!currentMentor) {
      setError('Please select a mentor first');
      return;
    }
    
    setLoading(true);
    setError(null);
    try {
      const response = await dialogueApi.start({
        session_id: sessionId,
        mentor_id: currentMentor,
        context: 'first_meeting',
      });

      const message = {
        id: crypto.randomUUID(),
        mentorMessage: response.mentor_message,
        options: response.options,
        sequence: response.sequence_number,
        timestamp: new Date().toISOString(),
        playerInput: null,
      };

      addMessage(message);
      setCurrentMessage(response);
      setAllOptions(response.options);
      setHasStarted(true);
      
      // Update current mentor to the one we just started dialogue with
      setCurrentMentor(currentMentor);
      
      // Reload session to get updated current_mentor_id from backend
      await loadSession(sessionId);
      
      // Reload relationships and profile
      await Promise.all([
        loadRelationships(sessionId),
        loadProfile(sessionId),
      ]);
      
      // Auto-save after starting dialogue (debounced)
      if (autoSaveTimeoutRef.current) {
        clearTimeout(autoSaveTimeoutRef.current);
      }
      autoSaveTimeoutRef.current = setTimeout(() => {
        autoSave().catch(err => {
          console.error('Auto-save failed:', err);
        });
        autoSaveTimeoutRef.current = null;
      }, 1000);
    } catch (err: any) {
      setError(err.message || 'Failed to start dialogue');
    } finally {
      setLoading(false);
    }
  };

  const handleChoice = async (optionId: string, optionText: string) => {
    if (!currentMessage) return;

    setLoading(true);
    setError(null);

    try {
      const response = await dialogueApi.respond({
        session_id: sessionId,
        mentor_id: currentMentor,
        player_input: optionText,
        input_type: 'guided',
        choice_id: optionId,
        sequence_number: currentMessage.sequence_number,
      });

      // Update the last message with player input (if it exists)
      if (dialogueHistory.length > 0) {
        const lastMessage = dialogueHistory[dialogueHistory.length - 1];
        // Update the existing message instead of adding a duplicate
        updateMessage(lastMessage.id, { playerInput: optionText });
      }

      // Add new mentor response
      const newMessage = {
        id: crypto.randomUUID(),
        mentorMessage: response.mentor_message,
        options: response.options,
        sequence: response.sequence_number,
        timestamp: new Date().toISOString(),
        playerInput: null,
      };

      addMessage(newMessage);
      setCurrentMessage(response);
      setAllOptions(response.options);
      
      // Show relationship update if present
      if (response.relationship_update) {
        setRelationshipUpdate(response.relationship_update);
        // Auto-dismiss after 5 seconds
        setTimeout(() => setRelationshipUpdate(null), 5000);
      }
      
      // Update current mentor if provided
      if (response.relationship_context?.mentor_id) {
        setCurrentMentor(response.relationship_context.mentor_id);
      }
      
      // Reload session, relationships, and profile to sync with backend
      await Promise.all([
        loadSession(sessionId),
        loadRelationships(sessionId),
        loadProfile(sessionId),
      ]);
      
      // Auto-save after dialogue interaction (debounced)
      if (autoSaveTimeoutRef.current) {
        clearTimeout(autoSaveTimeoutRef.current);
      }
      autoSaveTimeoutRef.current = setTimeout(() => {
        autoSave().catch(err => {
          // Silently handle auto-save errors
          console.error('Auto-save failed:', err);
        });
        autoSaveTimeoutRef.current = null;
      }, 1000); // 1 second delay to debounce rapid interactions
    } catch (err: any) {
      setError(err.message || 'Failed to process choice');
    } finally {
      setLoading(false);
    }
  };

  const handleMoreOptions = async () => {
    if (!currentMessage) return;

    setIsLoadingMoreOptions(true);
    setError(null);

    try {
      const response = await dialogueApi.getMoreOptions({
        session_id: sessionId,
        mentor_id: currentMentor,
        sequence_number: currentMessage.sequence_number,
      });

      // Merge new options with existing ones
      const mergedOptions = [...allOptions, ...response.additional_options];
      setAllOptions(mergedOptions);
      
      // Update current message with merged options
      const updatedMessage = {
        ...currentMessage,
        options: mergedOptions,
      };
      setCurrentMessage(updatedMessage);
      
      // Auto-save after getting more options (debounced)
      if (autoSaveTimeoutRef.current) {
        clearTimeout(autoSaveTimeoutRef.current);
      }
      autoSaveTimeoutRef.current = setTimeout(() => {
        autoSave().catch(err => {
          console.error('Auto-save failed:', err);
        });
        autoSaveTimeoutRef.current = null;
      }, 1000);
    } catch (err: any) {
      setError(err.message || 'Failed to generate more options');
    } finally {
      setIsLoadingMoreOptions(false);
    }
  };

  if (!hasStarted) {
    return (
      <div className="flex flex-col items-center justify-center h-full p-8">
        <MentorAvatar mentorId={currentMentor} />
        <div className="mt-8 text-center max-w-2xl">
          <h2 className="text-2xl font-semibold text-gray-900 mb-4">
            Ready to begin your journey?
          </h2>
          <p className="text-gray-600 mb-6">
            {mentorDetails 
              ? `You're about to meet ${mentorDetails.name}, ${mentorDetails.description.toLowerCase()}.`
              : currentMentor
              ? `You're about to meet your mentor and begin your philosophical journey.`
              : 'Select a mentor to begin your philosophical journey.'}
          </p>
          <button
            onClick={handleStartDialogue}
            disabled={isLoading}
            className="px-6 py-3 bg-gray-700 text-white rounded-md hover:bg-gray-800 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {isLoading ? 'Starting...' : 'Start Conversation'}
          </button>
        </div>
        {error && <ErrorMessage message={error} />}
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-hidden flex">
        <div className="w-1/3 bg-white border-r border-gray-200 p-6">
          <MentorAvatar mentorId={currentMentor} />
        </div>
        <div className="flex-1 flex flex-col overflow-hidden">
          <div className="flex-1 overflow-y-auto p-6">
            {relationshipUpdate && (
              <RelationshipUpdateIndicator
                understandingDelta={relationshipUpdate.understanding_delta}
                trustDelta={relationshipUpdate.trust_delta}
                impactDelta={relationshipUpdate.impact_delta}
                levelChanged={relationshipUpdate.level_changed}
                onDismiss={() => setRelationshipUpdate(null)}
              />
            )}
            <DialogueHistory messages={dialogueHistory} />
            {error && <ErrorMessage message={error} />}
          </div>
          <div className="border-t border-gray-200 p-6 bg-white">
            {isLoading ? (
              <div className="flex justify-center">
                <LoadingSpinner />
              </div>
            ) : currentMessage ? (
              <PlayerInput
                options={allOptions.length > 0 ? allOptions : (currentMessage.options || [])}
                onChoice={handleChoice}
                onMoreOptions={handleMoreOptions}
                isLoadingMoreOptions={isLoadingMoreOptions}
              />
            ) : null}
          </div>
        </div>
      </div>
    </div>
  );
}

