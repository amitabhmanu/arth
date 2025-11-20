import React from 'react';
import { useWorldStateStore } from '@/store/worldStateStore';
import { useRegionStore } from '@/store/regionStore';
import type { Region } from '@/types/regions';
import { StateChangeIndicator } from './StateChangeIndicator';
import './WorldStateView.css';

interface WorldStateViewProps {
  regions: Region[];
}

export const WorldStateView: React.FC<WorldStateViewProps> = () => {
  const { manager: worldStateManager } = useWorldStateStore();
  const { regions, manager: regionManager } = useRegionStore();

  if (!worldStateManager) {
    return <div>Loading world state...</div>;
  }

  const worldState = worldStateManager.getWorldState();
  const consequenceQueue = worldState.consequenceQueue || [];
  const globalState = worldState.globalState || {};

  return (
    <div className="world-state-view">
      <div className="world-state-view__section">
        <h2 className="world-state-view__title">Global State</h2>
        <div className="world-state-view__global-state">
          {Object.keys(globalState).length === 0 ? (
            <div className="world-state-view__empty">
              <div className="text-center py-8">
                <div className="text-6xl mb-4" aria-hidden="true">🌍</div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">No global changes yet</h3>
                <p className="text-gray-600 mb-4 max-w-2xl mx-auto">
                  The world state tracks how your choices and actions create lasting changes across regions. As you make decisions, the world will evolve around you.
                </p>
                <div className="bg-teal-50 border border-teal-200 rounded-lg p-4 max-w-2xl mx-auto text-left">
                  <h4 className="font-semibold text-teal-900 mb-2 flex items-center gap-2">
                    <span>💡</span> How world state changes:
                  </h4>
                  <ul className="list-disc list-inside space-y-2 text-sm text-teal-800">
                    <li><strong>Dialogue choices:</strong> Your responses in conversations with mentors create immediate and long-term effects</li>
                    <li><strong>Questline completion:</strong> Finishing questlines triggers consequences that ripple through the world</li>
                    <li><strong>Creations:</strong> Releasing your works to the world changes how regions and NPCs respond</li>
                    <li><strong>Investigations:</strong> Completing philosophical investigations can unlock new possibilities</li>
                    <li><strong>Relationships:</strong> Building relationships with mentors and NPCs affects regional dynamics</li>
                    <li>Changes will appear here as you progress through your journey</li>
                  </ul>
                </div>
              </div>
            </div>
          ) : (
            <div className="world-state-view__state-entries">
              {Object.entries(globalState).map(([regionId, state]) => (
                <div key={regionId} className="world-state-view__state-entry">
                  <h3 className="world-state-view__region-name">
                    {regionId}
                    <StateChangeIndicator
                      regionId={regionId}
                      regionState={regionManager?.getRegionState(regionId)}
                    />
                  </h3>
                  <div className="world-state-view__state-details">
                    {Object.entries(state as Record<string, any>).map(([key, value]) => (
                      <div key={key} className="world-state-view__state-item">
                        <span className="world-state-view__state-key">{key}:</span>
                        <span className="world-state-view__state-value">{String(value)}</span>
                      </div>
                    ))}
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>

      {consequenceQueue.length > 0 && (
        <div className="world-state-view__section">
          <h2 className="world-state-view__title">Pending Consequences</h2>
          <div className="world-state-view__consequence-queue">
            {consequenceQueue.map((consequence) => (
              <div key={consequence.id} className="world-state-view__consequence">
                <div className="world-state-view__consequence-header">
                  <span className="world-state-view__consequence-type">
                    {consequence.type.replace('_', ' ')}
                  </span>
                  {consequence.scheduledFor && (
                    <span className="world-state-view__consequence-scheduled">
                      Scheduled: {new Date(consequence.scheduledFor).toLocaleString()}
                    </span>
                  )}
                </div>
                <div className="world-state-view__consequence-effects">
                  {consequence.effects.map((effect, idx) => (
                    <div key={idx} className="world-state-view__consequence-effect">
                      <span className="world-state-view__consequence-region">
                        {effect.regionId}
                      </span>
                      <span className="world-state-view__consequence-changes">
                        {Object.keys(effect.changes).join(', ')}
                      </span>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

