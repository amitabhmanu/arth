import React, { useEffect, useState, useRef } from 'react';
import { useNavigate } from 'react-router-dom';
import { useDialogueStore } from '@/store/dialogueStore';
import { useGameStore } from '@/store/gameStore';
import { useRelationshipStore } from '@/store/relationshipStore';
import { useProfileStore } from '@/store/profileStore';
import { WisdomIcon } from '@/ui/components/common/WisdomIcon';
import { dialogueApi } from '@/services/api/dialogue';
import { getMentor, type MentorDetail } from '@/services/api/mentors';
import { DialogueHistory } from './DialogueHistory';
import { MentorAvatar } from './MentorAvatar';
import { PlayerInput } from './PlayerInput';
import { InteractionMenu } from './InteractionMenu';
import { InteractionMenuInline } from './InteractionMenuInline';
import { ConceptExplorer } from './ConceptExplorer';
import { FreeTextInput } from './FreeTextInput';
import { DialogueModeSelector, type DialogueMode } from './DialogueModeSelector';
import { RelationshipUpdateIndicator } from '@/ui/components/relationships/RelationshipUpdateIndicator';
import { ReflectionPrompt } from '@/ui/components/reflection/ReflectionPrompt';
import { ReasoningAnalysis } from '@/ui/components/reasoning/ReasoningAnalysis';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import { Button } from '@/ui/components/common/Button';
import { useJournalStore } from '@/store/journalStore';
import { reasoningApi } from '@/services/api/reasoning';
import type { ReasoningAnalysis as ReasoningAnalysisType } from '@/types/reasoning';
import type { ReflectionPrompt as ReflectionPromptType } from '@/types/journal';
import type { InteractionType, ComplexityLevel } from '@/types/dialogue';
import { extractTopicFromConversation } from '@/utils/topicExtraction';

interface DialogueViewProps {
  sessionId: string;
  onConsequenceApplied?: (consequences: any[]) => void;
}

export function DialogueView({ sessionId, onConsequenceApplied }: DialogueViewProps) {
  const navigate = useNavigate();
  // Wisdom tips
  // Removed auto-show wisdom tips - users can access them via WisdomIcon if needed
  // const dialogueIntroTip = useWisdomTip('dialogue-intro');
  // const dialogueChoicesTip = useWisdomTip('dialogue-choices');
  const { currentMessage, dialogueHistory, setCurrentMessage, addMessage, updateMessage, setLoading, setError, error, isLoading } = useDialogueStore();
  const { gameState, currentSession, loadSession, autoSave } = useGameStore();
  const { loadRelationships } = useRelationshipStore();
  const { loadProfile } = useProfileStore();
  const { generateAutoEntry, createReflectionPrompt, answerReflectionPrompt } = useJournalStore();
  const [hasStarted, setHasStarted] = useState(false);
  const [reasoningAnalysis, setReasoningAnalysis] = useState<ReasoningAnalysisType | null>(null);
  const [activeReflectionPrompt, setActiveReflectionPrompt] = useState<ReflectionPromptType | null>(null);
  const [isAnalyzingReasoning, setIsAnalyzingReasoning] = useState(false);
  const [lastChoiceText, setLastChoiceText] = useState<string | null>(null);
  const [hasDialogueHistory, setHasDialogueHistory] = useState<boolean>(false);
  const [historyLoaded, setHistoryLoaded] = useState<boolean>(false);
  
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
  }, [currentSession?.current_mentor_id, gameState]);
  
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
  const [showInteractionMenu, setShowInteractionMenu] = useState(false);
  const [dialogueMode, setDialogueMode] = useState<DialogueMode>('guided');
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

  // Auto-switch to guided mode when mentor asks a question
  useEffect(() => {
    if (currentMessage?.options && currentMessage.options.length > 0) {
      setDialogueMode('guided');
    }
  }, [currentMessage?.options]);

  // Cleanup auto-save timeout on unmount
  useEffect(() => {
    return () => {
      if (autoSaveTimeoutRef.current) {
        clearTimeout(autoSaveTimeoutRef.current);
      }
    };
  }, []);

  const loadHistory = async () => {
    if (!currentMentor) {
      setHasDialogueHistory(false);
      setHistoryLoaded(true);
      return;
    }
    setHistoryLoaded(false);
    try {
      const history = await dialogueApi.getHistory(sessionId, currentMentor);
      // Check if there's any actual dialogue history (not just empty records)
      const hasActualHistory = history.some(item => 
        (item.mentor_message && item.mentor_message.trim().length > 0) ||
        (item.player_input && item.player_input.trim().length > 0)
      );
      setHasDialogueHistory(hasActualHistory);
      setHistoryLoaded(true);
      // Convert history items to DialogueMessage format
      // This will be implemented when we have the full dialogue flow
    } catch (err: any) {
      setError(err.message || 'Failed to load dialogue history');
      setHasDialogueHistory(false);
      setHistoryLoaded(true);
    }
  };

  useEffect(() => {
    // Reset dialogue history state when mentor changes
    setHasDialogueHistory(false);
    setHistoryLoaded(false);
    
    // Load dialogue history when component mounts or currentMentor changes
    if (currentMentor) {
      loadHistory();
    } else {
      setHistoryLoaded(true);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sessionId, currentMentor]);

  // Removed auto-show wisdom tips - users can access them via WisdomIcon if needed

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

  const handleReasoningAnalysis = async (reasoning: string) => {
    if (!sessionId) return;
    setIsAnalyzingReasoning(true);
    try {
      const analysis = await reasoningApi.analyze(sessionId, {
        reasoning_text: reasoning,
        choice_text: lastChoiceText || undefined
      });
      setReasoningAnalysis(analysis);
    } catch (err: any) {
      // Error handling: Show user-friendly error message
      setError(err.message || 'Failed to analyze reasoning. Please try again.');
    } finally {
      setIsAnalyzingReasoning(false);
    }
  };

  const handleChoice = async (optionId: string, optionText: string, reasoning?: string) => {
    if (!currentMessage) return;

    setLoading(true);
    setError(null);
    setLastChoiceText(optionText);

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
      
      // Handle world state updates (consequences)
      if (response.world_state_update?.consequences_applied && onConsequenceApplied) {
        onConsequenceApplied(response.world_state_update.consequences_applied);
      }
      
      // Update current mentor if provided
      if (response.relationship_context?.mentor_id) {
        setCurrentMentor(response.relationship_context.mentor_id);
      }
      
      // Phase 4: Auto-generate journal entry after dialogue
      if (sessionId && currentMentor) {
        try {
          await generateAutoEntry(sessionId, {
            trigger: 'dialogue_complete',
            context: {
              mentor_id: currentMentor,
              region_id: currentSession?.current_region_id,
              choice_text: optionText,
              sequence_number: response.sequence_number
            }
          });
        } catch (err: any) {
          // Silently fail - journal entry generation is not critical for dialogue flow
          // Could log to error tracking service in production
        }
      }

      // Phase 4: Check if this is a significant choice and show reflection prompt
      const isSignificantChoice = response.relationship_update?.level_changed || 
                                  response.relationship_update?.understanding_delta > 10 ||
                                  response.relationship_update?.trust_delta > 10;
      
      if (isSignificantChoice && sessionId) {
        try {
          const prompt = await createReflectionPrompt(sessionId, {
            prompt_text: "What does this choice reveal about your values?",
            journal_entry_id: undefined
          });
          setActiveReflectionPrompt(prompt);
        } catch (err: any) {
          // Silently fail - reflection prompt is not critical for dialogue flow
          // Could log to error tracking service in production
        }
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

  const handleInitiateInteraction = async (
    interactionType: InteractionType,
    playerInput: string,
    extractedData?: Record<string, any>
  ) => {
    if (!currentMentor) return;

    // Special handling for request_multiple_perspectives - navigate directly
    if (interactionType === 'request_multiple_perspectives') {
      const topic = extractTopicFromConversation(dialogueHistory) || playerInput || 'this topic';
      navigate(
        `/viewpoints/${sessionId}?topic=${encodeURIComponent(topic)}&currentMentor=${currentMentor}`
      );
      return;
    }

    setLoading(true);
    setError(null);

    try {
      const response = await dialogueApi.initiateInteraction({
        session_id: sessionId,
        mentor_id: currentMentor,
        interaction_type: interactionType,
        player_input: playerInput,
        extracted_data: extractedData,
        sequence_number: currentMessage?.sequence_number
      });

      // Add player input message
      if (dialogueHistory.length > 0) {
        const lastMessage = dialogueHistory[dialogueHistory.length - 1];
        updateMessage(lastMessage.id, { playerInput: playerInput });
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
        setTimeout(() => setRelationshipUpdate(null), 5000);
      }

      // Reload session, relationships, and profile
      await Promise.all([
        loadSession(sessionId),
        loadRelationships(sessionId),
        loadProfile(sessionId),
      ]);

      // Auto-save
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
      setError(err.message || 'Failed to initiate interaction');
    } finally {
      setLoading(false);
    }
  };

  const handleExplainConcept = async (concept: string, complexityLevel?: ComplexityLevel) => {
    if (!currentMentor) return;

    setLoading(true);
    setError(null);

    try {
      const explanation = await dialogueApi.explainConcept({
        session_id: sessionId,
        mentor_id: currentMentor,
        concept: concept,
        complexity_level: complexityLevel,
        sequence_number: currentMessage?.sequence_number
      });

      // Format explanation with concept header for better visibility
      const formattedExplanation = `**Understanding ${concept}**\n\n${explanation.explanation}`;

      // Check if player input is already in the last message
      const lastMessage = dialogueHistory.length > 0 ? dialogueHistory[dialogueHistory.length - 1] : null;
      const playerInputText = `Can you explain ${concept}?`;
      const hasPlayerInput = lastMessage?.playerInput && 
        (lastMessage.playerInput.toLowerCase().includes(concept.toLowerCase()) || 
         lastMessage.playerInput.toLowerCase().includes('explain'));

      // Add player input if not already present
      if (!hasPlayerInput && lastMessage) {
        updateMessage(lastMessage.id, { playerInput: playerInputText });
      } else if (!hasPlayerInput && !lastMessage) {
        // If there's no history, add a message with just the player input
        addMessage({
          id: crypto.randomUUID(),
          mentorMessage: null,
          options: [],
          sequence: 0,
          timestamp: new Date().toISOString(),
          playerInput: playerInputText,
        });
      }

      // Add explanation to dialogue history
      const newMessage = {
        id: crypto.randomUUID(),
        mentorMessage: formattedExplanation,
        options: explanation.follow_up_questions.map((q, i) => ({
          id: `q_${i}`,
          type: 'guided' as const,
          text: q,
          description: 'Follow-up question'
        })),
        sequence: explanation.sequence_number,
        timestamp: new Date().toISOString(),
        playerInput: null,
      };

      addMessage(newMessage);
      setCurrentMessage({
        dialogue_id: sessionId,
        mentor_message: formattedExplanation,
        options: newMessage.options,
        sequence_number: explanation.sequence_number,
        metadata: { concept, complexity_level: explanation.complexity_level }
      });
      setAllOptions(newMessage.options);
      
      // Switch to guided mode to show follow-up questions
      setDialogueMode('guided');

      // Reload relationships
      await loadRelationships(sessionId);
    } catch (err: any) {
      setError(err.message || 'Failed to explain concept');
    } finally {
      setLoading(false);
    }
  };

  const getRelationshipLevel = (): number => {
    if (!currentMentor) return 1;
    const relationship = useRelationshipStore.getState().getRelationship(currentMentor);
    return relationship?.level || 1;
  };

  const isFirstInteraction = (): boolean => {
    if (!currentMentor) return true;
    
    // If history hasn't loaded yet, default to first interaction to avoid false positives
    if (!historyLoaded) {
      return true;
    }
    
    // Primary check: If there's any dialogue history in the store (actual messages exchanged), it's not first
    const hasHistoryInStore = dialogueHistory.some(msg => {
      const hasMentorMessage = msg.mentorMessage && msg.mentorMessage.trim().length > 0;
      const hasPlayerInput = msg.playerInput && msg.playerInput.trim().length > 0;
      return hasMentorMessage || hasPlayerInput;
    });
    if (hasHistoryInStore) {
      return false; // Clear evidence of previous interaction
    }
    
    // Check if we've loaded history from API and found any actual dialogue messages
    if (hasDialogueHistory) {
      return false; // API confirmed there's dialogue history
    }
    
    // Secondary check: Check relationship for evidence of actual interaction beyond initial state
    // A relationship record might exist with initial values (0, 0, 0, level 1) 
    // which is created when selecting a mentor, but that doesn't mean they've interacted
    const relationship = useRelationshipStore.getState().getRelationship(currentMentor);
    if (relationship) {
      // Check progression history - if there's more than just the initial meeting, they've interacted
      const progressionHistory = relationship.progressionHistory || [];
      if (progressionHistory.length > 1) {
        return false; // Multiple progression entries means they've interacted
      }
      
      // If there's only one entry, check if it's something other than initial_meeting
      if (progressionHistory.length === 1) {
        const firstEntry = progressionHistory[0];
        // If trigger exists and is not 'initial_meeting', they've had an interaction
        if (firstEntry.trigger && firstEntry.trigger !== 'initial_meeting') {
          return false;
        }
      }
      
      // Check if relationship has actually progressed beyond initial state
      // Initial state is: understanding=0, trust=0, impact=0, level=1
      // IMPORTANT: Only consider it NOT first if values have clearly increased from initial state
      const understanding = relationship.understanding ?? 0;
      const trust = relationship.trust ?? 0;
      const impact = relationship.impact ?? 0;
      const level = relationship.level ?? 1;
      
      const isAtInitialState = 
        understanding === 0 && 
        trust === 0 && 
        impact === 0 && 
        level === 1;
      
      // If NOT at initial state, they've interacted
      if (!isAtInitialState) {
        return false;
      }
      
      // If relationship exists but is at initial state (0, 0, 0, level 1) with only initial_meeting trigger,
      // it's still a first interaction - the relationship was just created when selecting the mentor
      // Continue to return true below
    }
    
    // Default: If no dialogue history and relationship is at initial state (or doesn't exist), it's first interaction
    // We default to "first interaction" unless we have clear evidence otherwise
    // This is the safe default - only show "Continue" if we have definitive proof of previous interaction
    return true;
  };

  const hasConceptOrTopic = (): boolean => {
    if (!dialogueHistory || dialogueHistory.length === 0) return false;
    
    // Check if we can extract a topic from the conversation
    const topic = extractTopicFromConversation(dialogueHistory);
    if (topic) return true;
    
    // Check recent messages for concept-related keywords
    const conceptKeywords = [
      'concept', 'teach', 'explain', 'understand', 'meaning', 'what is', 'what does',
      'how does', 'why', 'philosophy', 'belief', 'principle', 'virtue', 'wisdom',
      'practice', 'tradition', 'perspective', 'view', 'think', 'believe'
    ];
    
    // Check last 3 messages for concept-related content
    const recentMessages = dialogueHistory.slice(-3);
    for (const msg of recentMessages) {
      const text = `${msg.playerInput || ''} ${msg.mentorMessage || ''}`.toLowerCase();
      if (conceptKeywords.some(keyword => text.includes(keyword))) {
        return true;
      }
    }
    
    // Check if the current message metadata indicates concept/teaching interaction
    if (currentMessage?.metadata) {
      const metadata = currentMessage.metadata as any;
      if (metadata.concept || metadata.complexity_level) {
        return true;
      }
    }
    
    return false;
  };

  if (!hasStarted) {
    const isFirst = isFirstInteraction();
    const buttonText = isLoading 
      ? 'Starting...' 
      : isFirst 
        ? 'Start Interaction' 
        : 'Continue Interaction';
    
    return (
      <div className="flex flex-col items-center justify-center h-full p-8">
        <MentorAvatar mentorId={currentMentor} />
        <div className="mt-8 text-center max-w-2xl">
          <h2 className="text-2xl font-semibold text-gray-900 mb-4">
            Ready to begin your journey?
          </h2>
          <p className="text-gray-600 mb-6">
            {mentorDetails 
              ? `You're about to meet ${mentorDetails.name}${mentorDetails.description ? `, ${mentorDetails.description.toLowerCase()}` : ''}.`
              : currentMentor
              ? `You're about to meet your mentor and begin your philosophical journey.`
              : 'Select a mentor to begin your philosophical journey.'}
          </p>
          <button
            onClick={handleStartDialogue}
            disabled={isLoading}
            className="px-6 py-3 bg-gray-700 text-white rounded-md hover:bg-gray-800 disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {buttonText}
          </button>
        </div>
        {error && <ErrorMessage message={error} />}
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      <div className="flex-1 overflow-hidden flex">
        <div className="w-1/3 bg-white border-r border-gray-200 p-6 relative">
          <div className="absolute top-4 right-4">
            <WisdomIcon tipId="dialogue-intro" position="top-right" />
          </div>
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
            {reasoningAnalysis && (
              <div className="mb-4">
                <ReasoningAnalysis analysis={reasoningAnalysis} />
                <Button
                  variant="text"
                  onClick={() => setReasoningAnalysis(null)}
                  className="mt-2 text-sm"
                >
                  Dismiss
                </Button>
              </div>
            )}
            {activeReflectionPrompt && (
              <div className="mb-4">
                <ReflectionPrompt
                  prompt={activeReflectionPrompt}
                  onAnswer={async (response) => {
                    if (sessionId && activeReflectionPrompt) {
                      try {
                        await answerReflectionPrompt(sessionId, activeReflectionPrompt.id, response);
                        setActiveReflectionPrompt(null);
                      } catch (err: any) {
                        // Error handling: Show user-friendly error message
                        setError(err.message || 'Failed to save reflection. Please try again.');
                      }
                    }
                  }}
                />
              </div>
            )}
            <DialogueHistory messages={dialogueHistory} />
            {error && <ErrorMessage message={error} />}
            
            {/* View Multiple Perspectives Button - Only show when discussing concepts/topics */}
            {currentMessage && currentMentor && dialogueHistory.length > 0 && hasConceptOrTopic() && (
              <div className="mt-4 flex justify-center">
                <Button
                  variant="secondary"
                  onClick={() => {
                    const topic = extractTopicFromConversation(dialogueHistory);
                    if (topic) {
                      navigate(
                        `/viewpoints/${sessionId}?topic=${encodeURIComponent(topic)}&currentMentor=${currentMentor}`
                      );
                    } else {
                      // If no topic extracted, still navigate but let user enter topic
                      navigate(
                        `/viewpoints/${sessionId}?currentMentor=${currentMentor}`
                      );
                    }
                  }}
                >
                  View Multiple Perspectives
                </Button>
              </div>
            )}
          </div>
          <div className="border-t border-gray-200 p-6 bg-white space-y-4">
            {currentMentor && (
              <DialogueModeSelector
                currentMode={dialogueMode}
                onModeChange={setDialogueMode}
                disabled={isLoading || !currentMessage}
              />
            )}
            
            {isLoading ? (
              <div className="flex justify-center">
                <LoadingSpinner />
              </div>
            ) : currentMessage && currentMentor ? (
              <div className="transition-opacity duration-300">
                {dialogueMode === 'guided' && (
                  <div className="animate-fadeIn">
                    <PlayerInput
                      options={allOptions.length > 0 ? allOptions : (currentMessage.options || [])}
                      onChoice={handleChoice}
                      onMoreOptions={handleMoreOptions}
                      isLoadingMoreOptions={isLoadingMoreOptions}
                      enableFreeTextReasoning={true}
                      onReasoningAnalysis={handleReasoningAnalysis}
                      sessionId={sessionId}
                      mentorId={currentMentor}
                      onExplainConcept={handleExplainConcept}
                      onFreeTextInteraction={handleInitiateInteraction}
                      currentSequence={currentMessage.sequence_number}
                      mode={dialogueMode}
                    />
                  </div>
                )}
                
                {dialogueMode === 'free_text' && (
                  <div className="animate-fadeIn">
                    <FreeTextInput
                      sessionId={sessionId}
                      mentorId={currentMentor}
                      onFreeTextInteraction={handleInitiateInteraction}
                      onExplainConcept={handleExplainConcept}
                    />
                  </div>
                )}
                
                {dialogueMode === 'proactive' && (
                  <div className="animate-fadeIn">
                    <InteractionMenuInline
                      mentorId={currentMentor}
                      relationshipLevel={getRelationshipLevel()}
                      onSelect={handleInitiateInteraction}
                    />
                  </div>
                )}
                
                {dialogueMode === 'concepts' && (
                  <div className="animate-fadeIn">
                    <ConceptExplorer
                      sessionId={sessionId}
                      mentorId={currentMentor}
                      onExplainConcept={handleExplainConcept}
                    />
                  </div>
                )}
              </div>
            ) : null}
          </div>
        </div>
      </div>

      {showInteractionMenu && currentMentor && (
        <InteractionMenu
          mentorId={currentMentor}
          relationshipLevel={getRelationshipLevel()}
          onSelect={handleInitiateInteraction}
          onClose={() => setShowInteractionMenu(false)}
        />
      )}

    </div>
  );
}

