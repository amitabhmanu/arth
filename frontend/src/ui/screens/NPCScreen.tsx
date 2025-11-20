import React, { useEffect, useState, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useNPCStore } from '@/store/npcStore';
import { useRegionStore } from '@/store/regionStore';
import { NPCRelationshipNetwork } from '@/ui/components/npcs/NPCRelationshipNetwork';
import { NPCScheduleDisplay } from '@/ui/components/npcs/NPCScheduleDisplay';
import { NPCEditor } from '@/ui/components/npcs/NPCEditor';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import { useToastStore } from '@/store/toastStore';
import type { CreateNPCRequest } from '@/services/api/npcs';
import './NPCScreen.css';

export function NPCScreen() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();
  const { npcs, network, isLoading, error, loadNPCs, createNPC, loadNetwork } = useNPCStore();
  const { regions, loadRegions } = useRegionStore();
  const { showToast } = useToastStore();
  const [isCreating, setIsCreating] = useState(false);

  useEffect(() => {
    if (sessionId) {
      loadNPCs(sessionId);
      loadRegions(sessionId);
      // loadNetwork is called by NPCRelationshipNetwork component
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sessionId]);

  const handleCreate = useCallback(async (data: CreateNPCRequest) => {
    if (!sessionId) return;
    
    try {
      await createNPC(sessionId, data);
      showToast(`Created NPC: ${data.name}`, 'success');
      setIsCreating(false);
      // Reload NPCs and network to show the new NPC
      await loadNPCs(sessionId);
      await loadNetwork(sessionId);
    } catch (error: any) {
      console.error('Failed to create NPC:', error);
      showToast(error.message || 'Failed to create NPC', 'error');
    }
  }, [sessionId, createNPC, loadNPCs, loadNetwork, showToast]);

  if (isLoading && npcs.length === 0 && !isCreating) {
    return (
      <div className="npc-screen">
        <div className="npc-screen-loading">
          <LoadingSpinner size="lg" />
        </div>
      </div>
    );
  }

  const availableRegions = regions.map(region => ({
    id: region.id,
    name: region.name
  }));

  return (
    <div className="npc-screen">
      <header className="npc-screen-header">
        <div className="npc-screen-header-content">
          <Button variant="text" onClick={() => navigate(`/game/${sessionId}`)}>
            ← Back to Game
          </Button>
          <h1 className="npc-screen-title">NPCs & Relationships</h1>
          <Button onClick={() => setIsCreating(true)} className="ml-auto">
            Create NPC
          </Button>
        </div>
      </header>

      {error && (
        <div className="npc-screen-error">
          <ErrorMessage message={error} />
        </div>
      )}

      <main className="npc-screen-main">
        {isCreating && (
          <div className="npc-screen-create-form">
            <div className="bg-white p-4 sm:p-6 rounded-lg shadow-sm border border-gray-200 mb-6">
              <div className="flex items-center justify-between mb-4">
                <h2 className="text-lg sm:text-xl font-semibold">Create New NPC</h2>
                <Button variant="text" onClick={() => setIsCreating(false)}>
                  ×
                </Button>
              </div>
              <NPCEditor
                onSave={handleCreate}
                onCancel={() => setIsCreating(false)}
                isLoading={isLoading}
                availableRegions={availableRegions}
              />
            </div>
          </div>
        )}

        {sessionId && (
          <>
            <NPCRelationshipNetwork sessionId={sessionId} />
            <NPCScheduleDisplay sessionId={sessionId} />
          </>
        )}
      </main>
    </div>
  );
}

