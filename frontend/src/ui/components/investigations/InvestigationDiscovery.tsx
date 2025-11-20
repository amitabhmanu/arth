import { useState, useEffect, useMemo } from 'react';
import type { InvestigationDefinition } from '@/types/investigations';
import { useInvestigationStore } from '@/store/investigationStore';
import { InvestigationEngine } from '@/core/investigations/InvestigationEngine';

interface InvestigationDiscoveryProps {
  sessionId: string;
  region?: string;
  observations?: string[];
  onInvestigationDiscovered?: (investigationId: string) => void;
}

export function InvestigationDiscovery({
  sessionId,
  region,
  observations,
  onInvestigationDiscovered,
}: InvestigationDiscoveryProps) {
  const [discoverable, setDiscoverable] = useState<InvestigationDefinition[]>([]);
  const { state, loadAvailable, discoverInvestigation } = useInvestigationStore();
  const engine = new InvestigationEngine();

  // Memoize observations to prevent unnecessary re-renders
  const observationsKey = useMemo(() => {
    return observations ? observations.join(',') : '';
  }, [observations]);

  useEffect(() => {
    // Only load if we have a valid sessionId
    if (sessionId) {
      loadAvailable(sessionId, region, observations).catch((error) => {
        // Silently handle errors - investigations are optional
        console.warn('Failed to load investigations:', error);
      });
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sessionId, region, observationsKey]);

  useEffect(() => {
    const filtered = engine.checkDiscoveryTriggers(state.available, region, observations);
    setDiscoverable(filtered);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [state.available, region, observationsKey]);

  const handleDiscover = async (investigationId: string) => {
    const investigation = await discoverInvestigation(sessionId, investigationId);
    if (investigation && onInvestigationDiscovered) {
      onInvestigationDiscovered(investigationId);
    }
  };

  // Don't show anything if no investigations are discoverable
  // The empty state is handled by InvestigationList
  if (discoverable.length === 0) {
    return null;
  }

  return (
    <div className="p-4 bg-gradient-to-r from-blue-50 to-indigo-50 border-2 border-blue-300 rounded-lg mb-4 shadow-md">
      <div className="flex items-center gap-2 mb-3">
        <span className="text-2xl" aria-hidden="true">✨</span>
        <h3 className="text-lg font-semibold text-blue-900">
          Philosophical Investigation Available
        </h3>
        <span className="ml-auto text-xs bg-blue-200 text-blue-800 px-2 py-1 rounded-full font-medium">
          New
        </span>
      </div>
      {discoverable.map((investigation) => (
        <div key={investigation.investigation_id} className="mb-3 last:mb-0 bg-white rounded-lg p-3 border border-blue-200">
          <div className="flex justify-between items-start gap-4">
            <div className="flex-1">
              <h4 className="font-semibold text-gray-800 mb-1">{investigation.title}</h4>
              <p className="text-sm text-gray-600 mb-2">{investigation.description}</p>
              <div className="flex items-center gap-2">
                <span className="text-xs px-2 py-1 bg-gray-100 text-gray-700 rounded">
                  {investigation.category}
                </span>
                <span className="text-xs px-2 py-1 bg-purple-100 text-purple-700 rounded">
                  {investigation.challenge_type}
                </span>
              </div>
            </div>
            <button
              onClick={() => handleDiscover(investigation.investigation_id)}
              className="ml-4 px-5 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700 text-sm font-medium shadow-md hover:shadow-lg transition-all transform hover:scale-105 flex-shrink-0"
            >
              Investigate
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}

