import React, { useEffect, useState } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { useWorldStateStore } from '@/store/worldStateStore';
import { useRegionStore } from '@/store/regionStore';
import { useWisdomTip } from '@/ui/components/common/WisdomProvider';
import { WisdomIcon } from '@/ui/components/common/WisdomIcon';
import { WorldStateView } from '@/ui/components/worldState/WorldStateView';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import './WorldStateScreen.css';

export function WorldStateScreen() {
  const navigate = useNavigate();
  const { sessionId } = useParams<{ sessionId: string }>();
  const { 
    manager,
    isLoading, 
    error, 
    loadWorldState,
    processConsequenceQueue
  } = useWorldStateStore();
  const { regions, loadRegions } = useRegionStore();
  const [processing, setProcessing] = React.useState(false);
  
  // Wisdom tips
  const introTip = useWisdomTip('world-state-intro');
  const emptyTip = useWisdomTip('world-state-empty');
  const queueTip = useWisdomTip('world-state-queue');

  useEffect(() => {
    if (sessionId) {
      loadWorldState(sessionId);
      loadRegions(sessionId);
    }
  }, [sessionId, loadWorldState, loadRegions]);

  // Auto-show intro tip on first visit
  useEffect(() => {
    if (introTip.shouldShow && !introTip.isTipVisible('world-state-intro')) {
      introTip.showTip('world-state-intro', true);
    }
  }, [introTip.shouldShow]);

  // Show contextual tips
  useEffect(() => {
    if (!manager) return;
    
    const worldState = manager.getWorldState();
    const globalState = worldState.globalState || {};
    const consequenceQueue = worldState.consequenceQueue || [];
    const isEmpty = Object.keys(globalState).length === 0;
    const hasQueue = consequenceQueue.length > 0;
    
    // Show/hide empty state tip based on state
    if (isEmpty) {
      // Show tip if state is empty, tip should be shown, and tip is not already visible
      if (emptyTip.shouldShow && !emptyTip.isTipVisible('world-state-empty')) {
        emptyTip.showTip('world-state-empty', true);
      }
    } else {
      // Hide tip if state is no longer empty
      if (emptyTip.isTipVisible('world-state-empty')) {
        emptyTip.hideTip('world-state-empty');
      }
    }
    
    // Show/hide queue tip based on queue state
    if (hasQueue) {
      // Show tip if queue has items, tip should be shown, and tip is not already visible
      if (queueTip.shouldShow && !queueTip.isTipVisible('world-state-queue')) {
        queueTip.showTip('world-state-queue', true);
      }
    } else {
      // Hide tip if queue is empty
      if (queueTip.isTipVisible('world-state-queue')) {
        queueTip.hideTip('world-state-queue');
      }
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [manager]);

  const handleBack = () => {
    if (sessionId) {
      navigate(`/game/${sessionId}`);
    } else {
      navigate('/menu');
    }
  };

  const handleProcessQueue = async () => {
    if (!sessionId || processing) return;

    setProcessing(true);
    try {
      await processConsequenceQueue(sessionId);
    } catch (err: any) {
      alert(err.message || 'Failed to process consequence queue');
    } finally {
      setProcessing(false);
    }
  };

  if (isLoading && !manager) {
    return (
      <div className="world-state-screen">
        <LoadingSpinner />
      </div>
    );
  }

  if (error && !manager) {
    return (
      <div className="world-state-screen">
        <ErrorMessage message={error} />
        <Button onClick={handleBack}>Back</Button>
      </div>
    );
  }

  const consequenceQueue = manager?.getWorldState().consequenceQueue || [];

  return (
    <div className="world-state-screen">
      <div className="world-state-screen__header">
        <h1 className="world-state-screen__title">World State</h1>
        <div className="world-state-screen__actions">
          <WisdomIcon tipId="world-state-intro" position="top-right" />
          {consequenceQueue.length > 0 && (
            <Button
              onClick={handleProcessQueue}
              disabled={processing}
              variant="secondary"
            >
              {processing ? 'Processing...' : 'Process Queue'}
            </Button>
          )}
          <Button onClick={handleBack} variant="secondary">Back</Button>
        </div>
      </div>

      <div className="world-state-screen__content">
        <WorldStateView regions={regions} />
      </div>
    </div>
  );
}

