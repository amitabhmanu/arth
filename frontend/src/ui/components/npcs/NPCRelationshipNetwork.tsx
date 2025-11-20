import React, { useEffect, useRef } from 'react';
import { useNPCStore } from '@/store/npcStore';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import './NPCRelationshipNetwork.css';

interface NPCRelationshipNetworkProps {
  sessionId: string;
}

export function NPCRelationshipNetwork({ sessionId }: NPCRelationshipNetworkProps) {
  const { network, isLoading, loadNetwork } = useNPCStore();
  const hasLoadedRef = useRef<string | null>(null);
  const isLoadingRef = useRef<boolean>(false);

  // Reset refs when sessionId changes
  useEffect(() => {
    if (hasLoadedRef.current !== sessionId) {
      hasLoadedRef.current = null;
      isLoadingRef.current = false;
    }
  }, [sessionId]);

  useEffect(() => {
    let isMounted = true;
    
    // Only load if:
    // 1. We have a sessionId
    // 2. We haven't loaded for this sessionId yet
    // 3. We're not currently loading (neither our ref nor the store)
    // 4. We don't already have network data for this session
    if (
      sessionId &&
      hasLoadedRef.current !== sessionId &&
      !isLoadingRef.current &&
      !isLoading &&
      !network
    ) {
      hasLoadedRef.current = sessionId;
      isLoadingRef.current = true;
      
      loadNetwork(sessionId)
        .then(() => {
          if (isMounted) {
            isLoadingRef.current = false;
          }
        })
        .catch((error) => {
          // Silently handle errors - they're already handled by the store
          console.error('Failed to load network:', error);
          if (isMounted) {
            isLoadingRef.current = false;
            // Reset the ref on error so we can retry if sessionId changes
            hasLoadedRef.current = null;
          }
        });
    }
    
    return () => {
      isMounted = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sessionId]);

  if (isLoading) {
    return (
      <div className="npc-network">
        <LoadingSpinner size="small" />
      </div>
    );
  }

  if (!network || network.total_npcs === 0) {
    return (
      <div className="npc-network">
        <div className="text-center p-6 bg-white rounded-lg border-2 border-dashed border-gray-300">
          <div className="text-6xl mb-4" aria-hidden="true">👥</div>
          <h3 className="text-xl font-semibold text-gray-900 mb-2">No NPCs or relationships yet</h3>
          <p className="text-gray-600 mb-4 max-w-2xl mx-auto">
            NPCs (Non-Player Characters) populate the world and can form relationships with each other. These relationships evolve based on your actions and choices.
          </p>
          <div className="bg-orange-50 border border-orange-200 rounded-lg p-4 max-w-2xl mx-auto text-left">
            <h4 className="font-semibold text-orange-900 mb-2 flex items-center gap-2">
              <span>💡</span> How to add NPCs:
            </h4>
            <ol className="list-decimal list-inside space-y-2 text-sm text-orange-800">
              <li>Click the <strong>"Create NPC"</strong> button in the header above</li>
              <li>Enter an NPC ID (e.g., "merchant_1", "scholar_2")</li>
              <li>Provide a name and select an NPC type (Merchant, Scholar, Traveler, etc.)</li>
              <li>Optionally assign the NPC to a specific region and location</li>
              <li>Click <strong>"Create NPC"</strong> to add them to the world</li>
              <li>NPCs will form relationships with each other as you interact with them</li>
            </ol>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="npc-network">
      <div className="npc-network-header">
        <h3 className="npc-network-title">NPC Relationship Network</h3>
        <div className="npc-network-stats">
          <span>{network.total_npcs} NPCs</span>
          <span>{network.total_relationships} Relationships</span>
        </div>
      </div>
      
      <div className="npc-network-npcs">
        <h4 className="npc-network-section-title">NPCs</h4>
        <div className="npc-network-npc-list">
          {network.npcs.map((npc) => (
            <div key={npc.id} className="npc-network-npc-item">
              <span className="npc-network-npc-name">{npc.name}</span>
              <span className="npc-network-npc-type">{npc.type}</span>
              {npc.region_id && (
                <span className="npc-network-npc-region">{npc.region_id}</span>
              )}
            </div>
          ))}
        </div>
      </div>
      
      {network.relationships.length > 0 && (
        <div className="npc-network-relationships">
          <h4 className="npc-network-section-title">Relationships</h4>
          <div className="npc-network-relationship-list">
            {network.relationships.map((rel, index) => (
              <div key={index} className="npc-network-relationship-item">
                <span className="npc-network-relationship-npcs">
                  {rel.npc1.name} ↔ {rel.npc2.name}
                </span>
                <span className={`npc-network-relationship-type ${rel.relationship_level}`}>
                  {rel.relationship_type} ({rel.relationship_level})
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}

