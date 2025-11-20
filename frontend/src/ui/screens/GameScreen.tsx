import React, { useEffect, useState, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useGameStore } from '@/store/gameStore';
import { useDialogueStore } from '@/store/dialogueStore';
import { useRegionStore } from '@/store/regionStore';
import { useTimeStore } from '@/store/timeStore';
import { useTimeOfDayStore } from '@/store/timeOfDayStore';
import { useWorldStateStore } from '@/store/worldStateStore';
import { useNarrativeStore } from '@/store/narrativeStore';
import { useAuthStore } from '@/store/authStore';
import { WisdomIcon } from '@/ui/components/common/WisdomIcon';
import { DialogueView } from '@/ui/components/dialogue/DialogueView';
import { AttentionPointsDisplay } from '@/ui/components/time/AttentionPointsDisplay';
import { TimeOfDayDisplay } from '@/ui/components/time/TimeOfDayDisplay';
import { StateChangeIndicator } from '@/ui/components/worldState/StateChangeIndicator';
import { ConsequenceFeedback } from '@/ui/components/worldState/ConsequenceFeedback';
import { SynthesisCrisisView } from '@/ui/components/synthesis/SynthesisCrisisView';
import { SynthesisErrorBoundary } from '@/ui/components/synthesis/SynthesisErrorBoundary';
import { Act1Intro } from '@/ui/components/narrative/Act1Intro';
import { DisruptionTrigger } from '@/ui/components/narrative/DisruptionTrigger';
import { Act1Transition } from '@/ui/components/narrative/Act1Transition';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import { DropdownMenu } from '@/ui/components/common/DropdownMenu';
import { 
  Map, User, BarChart3, BookOpen, 
  Users, UserCircle, Globe, Route,
  Lightbulb, Eye, Palette, ScrollText,
  Clock, MoreVertical, LogOut, Search,
  Bookmark, Trophy
} from 'lucide-react';
import { useSynthesisStore } from '@/store/synthesisStore';
import { useLensStore } from '@/store/lensStore';
import type { Consequence } from '@/types/worldState';
import type { SynthesisCrisis } from '@/types/synthesis';
import type { DisruptionTrigger as DisruptionTriggerType } from '@/services/api/narrative';

export function GameScreen() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();
  const { user, logout } = useAuthStore();
  const { currentSession, gameState, loadSession, isLoading, error, isAutoSaving, lastSavedAt } = useGameStore();
  const { clearHistory } = useDialogueStore();
  const { currentRegionId, regions, loadRegions, manager: regionManager } = useRegionStore();
  const { manager: timeManager, loadTimeAllocation } = useTimeStore();
  const { currentTime, loadCurrentTime, isLoading: timeLoading, error: timeError } = useTimeOfDayStore();
  const { manager: worldStateManager, loadWorldState } = useWorldStateStore();
  const { activeCrises, checkTrigger, resolveCrisis, loadCrises } = useSynthesisStore();
  const { 
    act1Status, 
    disruptionTriggers, 
    currentTransition,
    loadAct1Status, 
    loadDisruptionTriggers, 
    triggerDisruption, 
    completeAct1,
    isLoading: narrativeLoading 
  } = useNarrativeStore();
  const { activeLens, lensInfo, loadActiveLens } = useLensStore();
  const [recentConsequences, setRecentConsequences] = useState<Consequence[]>([]);
  const [activeCrisis, setActiveCrisis] = useState<SynthesisCrisis | null>(null);
  const [isResolvingCrisis, setIsResolvingCrisis] = useState(false);
  const [showAct1Intro, setShowAct1Intro] = useState(false);
  const [selectedTrigger, setSelectedTrigger] = useState<DisruptionTriggerType | null>(null);
  const [showDisruptionTrigger, setShowDisruptionTrigger] = useState(false);
  const [showAct1Transition, setShowAct1Transition] = useState(false);

  useEffect(() => {
    if (sessionId && !currentSession) {
      loadSession(sessionId);
    }
  }, [sessionId, currentSession, loadSession]);

  // Load Act I status and disruption triggers
  useEffect(() => {
    if (sessionId) {
      loadAct1Status(sessionId);
      loadDisruptionTriggers();
      loadActiveLens(sessionId);
    }
  }, [sessionId, loadAct1Status, loadDisruptionTriggers, loadActiveLens]);

  // Check if we should show Act I intro
  useEffect(() => {
    if (act1Status && !act1Status.disruption_triggered && !showAct1Intro && !showDisruptionTrigger) {
      setShowAct1Intro(true);
    }
  }, [act1Status, showAct1Intro, showDisruptionTrigger]);

  // Check if Act I is complete and should show transition
  useEffect(() => {
    if (act1Status?.act1_completed && currentTransition && !showAct1Transition) {
      setShowAct1Transition(true);
    }
  }, [act1Status, currentTransition, showAct1Transition]);

  useEffect(() => {
    if (sessionId) {
      loadRegions(sessionId);
      loadTimeAllocation(sessionId);
      loadWorldState(sessionId);
      loadCurrentTime(sessionId);
      // Phase 4: Load active crises and check for triggers
      loadCrises(sessionId, false).then(() => {
        checkSynthesisCrisis();
      });
    }
  }, [sessionId, loadRegions, loadTimeAllocation, loadWorldState, loadCrises, loadCurrentTime]);

  // Phase 4: Show active crisis when one becomes available
  useEffect(() => {
    if (activeCrises.length > 0 && !activeCrisis) {
      setActiveCrisis(activeCrises[0]);
    }
  }, [activeCrises, activeCrisis]);

  // Phase 4: Check for synthesis crisis periodically
  useEffect(() => {
    if (!sessionId) return;
    
    const interval = setInterval(async () => {
      try {
        const result = await checkTrigger(sessionId);
        if (result.should_trigger && result.crisis_id) {
          // Reload active crises to get the new one
          await loadCrises(sessionId, false);
        }
      } catch (err) {
        console.error('Failed to check synthesis crisis trigger:', err);
      }
    }, 30000); // Check every 30 seconds

    return () => clearInterval(interval);
  }, [sessionId, checkTrigger, loadCrises]);

  // Keyboard shortcut: Escape to close synthesis crisis modal
  useEffect(() => {
    const handleEscape = (e: KeyboardEvent) => {
      if (e.key === 'Escape' && activeCrisis && !isResolvingCrisis) {
        setActiveCrisis(null);
      }
    };
    
    if (activeCrisis) {
      window.addEventListener('keydown', handleEscape);
      return () => window.removeEventListener('keydown', handleEscape);
    }
  }, [activeCrisis, isResolvingCrisis]);

  const handleTriggerSelected = (trigger: DisruptionTriggerType) => {
    setSelectedTrigger(trigger);
    setShowAct1Intro(false);
    setShowDisruptionTrigger(true);
  };

  const handleDisruptionConfirm = async (playerResponse?: string) => {
    if (!sessionId || !selectedTrigger) return;
    try {
      await triggerDisruption(sessionId, selectedTrigger.id, playerResponse);
      setShowDisruptionTrigger(false);
      setSelectedTrigger(null);
      // Reload session to get updated game state
      if (currentSession) {
        await loadSession(sessionId);
      }
    } catch (error) {
      console.error('Failed to trigger disruption:', error);
    }
  };

  const handleAct1TransitionContinue = async () => {
    setShowAct1Transition(false);
    // Reload session to get updated game state
    if (sessionId && currentSession) {
      await loadSession(sessionId);
    }
  };

  const handleCompleteAct1 = async () => {
    if (!sessionId) return;
    try {
      await completeAct1(sessionId, true);
      setShowAct1Transition(true);
    } catch (error) {
      console.error('Failed to complete Act I:', error);
    }
  };

  const checkSynthesisCrisis = async () => {
    if (!sessionId) return;
    try {
      // First reload active crises
      await loadCrises(sessionId, false);
      
      // Check for new triggers
      const result = await checkTrigger(sessionId);
      if (result.should_trigger && result.crisis_id) {
        // Reload again to get the new crisis
        await loadCrises(sessionId, false);
      }
      
      // Show first active crisis if any
      if (activeCrises.length > 0 && !activeCrisis) {
        setActiveCrisis(activeCrises[0]);
      }
    } catch (err) {
      console.error('Failed to check synthesis crisis:', err);
    }
  };

  const handleResolveCrisis = async (resolution: {
    choice: string;
    reasoning: string;
    synthesis_approach: string;
  }) => {
    if (!sessionId || !activeCrisis) return;
    
    setIsResolvingCrisis(true);
    try {
      await resolveCrisis(sessionId, activeCrisis.id, resolution);
      setActiveCrisis(null);
      // Reload to get updated state
      if (sessionId) {
        await loadSession(sessionId);
      }
    } catch (err) {
      console.error('Failed to resolve crisis:', err);
    } finally {
      setIsResolvingCrisis(false);
    }
  };

  // Note: Wisdom tip is now only shown when user clicks the WisdomIcon
  // Removed auto-show to avoid interfering with gameplay


  const handleBack = () => {
    navigate('/menu');
  };


  const handleLogout = () => {
    logout();
    navigate('/login');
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

  // Navigation items grouped by philosophical area
  const coreJourneyItems = sessionId ? [
    { 
      icon: Map, 
      path: `/regions/${sessionId}`, 
      tooltip: 'Explore regions and navigate your philosophical journey',
      label: 'Regions'
    },
    { 
      icon: User, 
      path: `/mentors/${sessionId}`, 
      tooltip: 'Switch between philosophical mentors and guides',
      label: 'Mentor'
    },
    { 
      icon: BarChart3, 
      path: `/profile/${sessionId}`, 
      tooltip: 'View your evolving philosophical profile and beliefs',
      label: 'Profile'
    },
    { 
      icon: BookOpen, 
      path: `/journal/${sessionId}`, 
      tooltip: 'Reflect on your journey through personal journal entries',
      label: 'Journal'
    },
    { 
      icon: Bookmark, 
      path: `/memories/${sessionId}`, 
      tooltip: 'View and manage your collected memories and bookmarked moments',
      label: 'Memories'
    },
  ] : [];

  const relationshipsItems = sessionId ? [
    { 
      icon: Users, 
      path: `/relationships/${sessionId}`, 
      tooltip: 'Track relationships and connections with mentors',
      label: 'Relationships'
    },
    { 
      icon: UserCircle, 
      path: `/npcs/${sessionId}`, 
      tooltip: 'Interact with non-player characters in your world',
      label: 'NPCs'
    },
  ] : [];

  const worldNarrativeItems = sessionId ? [
    { 
      icon: Globe, 
      path: `/world-state/${sessionId}`, 
      tooltip: 'Monitor the state of your philosophical world',
      label: 'World State'
    },
    { 
      icon: Route, 
      path: `/questlines/${sessionId}`, 
      tooltip: 'Follow narrative questlines and story arcs',
      label: 'Questlines'
    },
  ] : [];

  const knowledgeItems = sessionId ? [
    { 
      icon: Lightbulb, 
      path: `/insights/${sessionId}`, 
      tooltip: 'Discover insights and philosophical revelations',
      label: 'Insights'
    },
    { 
      icon: Search, 
      path: `/investigations/${sessionId}`, 
      tooltip: 'Explore philosophical paradoxes, puzzles, and challenging questions',
      label: 'Investigations'
    },
    { 
      icon: Trophy, 
      path: `/achievements/${sessionId}`, 
      tooltip: 'View your unlocked achievements and progress',
      label: 'Achievements'
    },
    { 
      icon: Eye, 
      path: `/lens/${sessionId}`, 
      tooltip: lensInfo ? `View through ${lensInfo.name} lens` : 'Switch philosophical lenses',
      label: lensInfo ? `Lens: ${lensInfo.name}` : 'Lens'
    },
  ] : [];

  const creationItems = sessionId ? [
    { 
      icon: Palette, 
      path: `/creations/${sessionId}`, 
      tooltip: 'View your philosophical creations and works',
      label: 'Creations'
    },
    { 
      icon: ScrollText, 
      path: `/legacy/${sessionId}`, 
      tooltip: 'Explore your lasting legacy and impact',
      label: 'Legacy'
    },
  ] : [];

  // Prepare dropdown menu items with groups
  const moreMenuItems = [
    { 
      type: 'group' as const, 
      label: 'Relationships & Social', 
      items: relationshipsItems.map(item => ({
        ...item,
        onClick: () => {
          if (item.path) {
            navigate(item.path);
          }
        }
      }))
    },
    { 
      type: 'group' as const, 
      label: 'World & Narrative', 
      items: worldNarrativeItems.map(item => ({
        ...item,
        onClick: () => {
          if (item.path) {
            navigate(item.path);
          }
        }
      }))
    },
    { 
      type: 'group' as const, 
      label: 'Knowledge & Reflection', 
      items: knowledgeItems.map(item => ({
        ...item,
        onClick: () => {
          if (item.path) {
            navigate(item.path);
          }
        }
      }))
    },
    { 
      type: 'group' as const, 
      label: 'Creation & Legacy', 
      items: creationItems.map(item => ({
        ...item,
        onClick: () => {
          if (item.path) {
            navigate(item.path);
          }
        }
      }))
    },
  ].filter(group => group.items.length > 0);

  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      <header className="bg-white border-b border-gray-200 px-4 py-2 shadow-sm">
        {/* Primary row: Back, Session Name, Region, Main Navigation */}
        <div className="flex justify-between items-center gap-3">
          <div className="flex items-center gap-2 flex-shrink-0">
            <Button variant="text" onClick={handleBack} className="text-sm px-2">
              ←
            </Button>
            <h1 className="text-lg font-semibold text-gray-900 truncate max-w-[200px]">
              {currentSession.session_name}
            </h1>
            {currentRegionId && (
              <div className="flex items-center gap-1.5">
                <span className="text-xs text-gray-600 truncate max-w-[120px]">
                  {regions.find(r => r.id === currentRegionId)?.name || currentRegionId}
                </span>
                <StateChangeIndicator
                  regionId={currentRegionId}
                  regionState={regionManager?.getRegionState(currentRegionId)}
                />
              </div>
            )}
          </div>
          
          <div className="flex items-center gap-1 flex-1 justify-end min-w-0">
            {sessionId && (
              <>
                {/* Core Journey Group */}
                <div className="flex items-center gap-0.5 border-r border-gray-200 pr-1.5 mr-1.5">
                  {coreJourneyItems.map((item) => {
                    const Icon = item.icon;
                    return (
                      <Button
                        key={item.path}
                        variant="text"
                        onClick={(e) => {
                          e.preventDefault();
                          e.stopPropagation();
                          if (item.path) {
                            navigate(item.path);
                          }
                        }}
                        className="px-2 py-1.5 group relative"
                        title={item.tooltip}
                      >
                        <Icon className="w-5 h-5 text-gray-600 group-hover:text-gray-900 transition-colors" />
                        <span className="absolute top-full left-1/2 transform -translate-x-1/2 mt-2 px-2 py-1 bg-gray-900 text-white text-xs rounded shadow-lg opacity-0 group-hover:opacity-100 pointer-events-none whitespace-nowrap z-50 transition-opacity duration-200 max-w-xs text-center">
                          {item.tooltip}
                          <span className="absolute bottom-full left-1/2 transform -translate-x-1/2 mb-0 border-4 border-transparent border-b-gray-900"></span>
                        </span>
                      </Button>
                    );
                  })}
                </div>

                {/* More Menu */}
                {moreMenuItems.length > 0 && (
                  <DropdownMenu
                    trigger={
                      <MoreVertical className="w-5 h-5 text-gray-600" />
                    }
                    groups={moreMenuItems}
                    align="right"
                  />
                )}
              </>
            )}
            <div className="flex items-center gap-2 ml-2 pl-2 border-l border-gray-200">
              {isAutoSaving && (
                <span className="text-xs text-gray-500 whitespace-nowrap">Saving...</span>
              )}
              {!isAutoSaving && lastSavedAt && (
                <span className="text-xs text-gray-400 whitespace-nowrap">
                  Saved {new Date(lastSavedAt).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                </span>
              )}
              {user && (
                <div className="flex items-center gap-1.5 px-2">
                  <WisdomIcon tipId="game-screen-intro" position="top-right" />
                  <span className="text-xs text-gray-700 font-medium whitespace-nowrap">
                    {user.username}
                  </span>
                  {sessionId && (
                    <>
                      {timeLoading ? (
                        <span className="text-xs text-gray-400">Loading...</span>
                      ) : timeError ? (
                        <span className="text-xs text-red-400" title={timeError}>Time error</span>
                      ) : currentTime ? (
                        <TimeOfDayDisplay
                          phase={currentTime.current_phase}
                          dayNumber={currentTime.day_number}
                          phaseNumber={currentTime.phase_number}
                        />
                      ) : (
                        <span className="text-xs text-gray-400">No time data</span>
                      )}
                    </>
                  )}
                  {sessionId && timeManager && (
                    <>
                      <button
                        onClick={(e) => {
                          e.preventDefault();
                          e.stopPropagation();
                          navigate(`/time/${sessionId}`);
                        }}
                        className="flex items-center px-1.5 py-0.5 rounded hover:bg-gray-100 transition-colors"
                        title="Attention points"
                      >
                        <AttentionPointsDisplay
                          onClick={() => {
                            if (sessionId) {
                              navigate(`/time/${sessionId}`);
                            }
                          }}
                          compact={true}
                        />
                      </button>
                      <Button
                        variant="text"
                        onClick={(e) => {
                          e.preventDefault();
                          e.stopPropagation();
                          if (sessionId) {
                            navigate(`/time/${sessionId}`);
                          }
                        }}
                        className="px-1.5 py-0.5 group relative"
                        title="Manage your time and attention points"
                      >
                        <Clock className="w-4 h-4 text-gray-600 group-hover:text-gray-900 transition-colors" />
                      </Button>
                    </>
                  )}
                  <Button 
                    variant="text" 
                    onClick={handleLogout}
                    className="px-1.5 py-1.5 group relative"
                    title="Logout"
                  >
                    <LogOut className="w-4 h-4 text-gray-600 group-hover:text-red-600 transition-colors" />
                  </Button>
                </div>
              )}
            </div>
          </div>
        </div>
      </header>

      <main className="flex-1 overflow-hidden relative">
        {/* Act I Narrative Overlays */}
        {showAct1Intro && disruptionTriggers.length > 0 && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-2 sm:p-4">
            <Act1Intro
              triggers={disruptionTriggers}
              selectedTrigger={selectedTrigger}
              onSelectTrigger={handleTriggerSelected}
              onContinue={() => {
                if (selectedTrigger) {
                  setShowAct1Intro(false);
                  setShowDisruptionTrigger(true);
                }
              }}
              isLoading={narrativeLoading}
            />
          </div>
        )}

        {showDisruptionTrigger && selectedTrigger && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-2 sm:p-4">
            <DisruptionTrigger
              trigger={selectedTrigger}
              onConfirm={handleDisruptionConfirm}
              onCancel={() => {
                setShowDisruptionTrigger(false);
                setShowAct1Intro(true);
              }}
              isLoading={narrativeLoading}
            />
          </div>
        )}

        {showAct1Transition && currentTransition && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-2 sm:p-4">
            <Act1Transition
              transition={currentTransition}
              onContinue={handleAct1TransitionContinue}
            />
          </div>
        )}

        {/* Act I completion check - show button if requirements met */}
        {act1Status && !act1Status.act1_completed && act1Status.requirements_met && 
         Object.values(act1Status.requirements_met).every(v => v === true) && (
          <div className="fixed bottom-4 right-4 z-40">
            <Button
              onClick={handleCompleteAct1}
              variant="primary"
              disabled={narrativeLoading}
            >
              {narrativeLoading ? 'Completing...' : 'Complete Act I'}
            </Button>
          </div>
        )}

        <ConsequenceFeedback
          consequences={recentConsequences}
          onDismiss={() => setRecentConsequences([])}
        />
        {activeCrisis && (
          <div 
            className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center z-50 p-2 sm:p-4"
            role="presentation"
            aria-hidden="false"
          >
            <div className="bg-white rounded-lg max-w-3xl w-full max-h-[95vh] sm:max-h-[90vh] overflow-y-auto m-2 sm:m-0">
              <SynthesisErrorBoundary onClose={() => setActiveCrisis(null)}>
                <SynthesisCrisisView
                  crisis={activeCrisis}
                  onResolve={handleResolveCrisis}
                  isLoading={isResolvingCrisis}
                />
              </SynthesisErrorBoundary>
            </div>
          </div>
        )}
        <DialogueView 
          sessionId={currentSession.id}
          onConsequenceApplied={(consequences: Consequence[]) => {
            setRecentConsequences(consequences);
            // Phase 4: Check for synthesis crisis after consequences
            if (sessionId) {
              checkSynthesisCrisis();
            }
          }}
        />
      </main>
    </div>
  );
}

