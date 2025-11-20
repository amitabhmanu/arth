import type { PhilosophicalInvestigation } from '@/types/investigations';
import { useInvestigationStore } from '@/store/investigationStore';
import { AvailableInvestigations } from './AvailableInvestigations';

interface InvestigationListProps {
  sessionId: string;
  onInvestigationSelect?: (investigation: PhilosophicalInvestigation) => void;
}

export function InvestigationList({ sessionId, onInvestigationSelect }: InvestigationListProps) {
  const { state, setActiveInvestigation } = useInvestigationStore();
  
  // Note: loadDiscovered is called by InvestigationsScreen, not here
  // to avoid duplicate calls and infinite loops

  const handleInvestigationClick = (investigation: PhilosophicalInvestigation) => {
    setActiveInvestigation(investigation);
    if (onInvestigationSelect) {
      onInvestigationSelect(investigation);
    }
  };

  if (state.discovered.length === 0) {
    return (
      <div className="p-6 bg-white rounded-lg shadow-lg border-2 border-dashed border-gray-300">
        <div className="text-center">
          <div className="text-6xl mb-4" aria-hidden="true">🔍</div>
          <h3 className="text-xl font-semibold text-gray-900 mb-2">No investigations discovered yet</h3>
          <p className="text-gray-600 mb-4 max-w-2xl mx-auto">
            Investigations are discovered by exploring regions. When you visit a region that matches certain conditions, 
            you'll see a discovery card appear with an "Investigate" button.
          </p>
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 max-w-2xl mx-auto text-left">
            <h4 className="font-semibold text-blue-900 mb-2 flex items-center gap-2">
              <span>💡</span> How to discover investigations:
            </h4>
            <ol className="list-decimal list-inside space-y-2 text-sm text-blue-800">
              <li>Go to the <strong>Region Selection</strong> screen</li>
              <li>Select and view a region</li>
              <li>Look for the blue <strong>"Philosophical Investigation Available"</strong> card</li>
              <li>Click <strong>"Investigate"</strong> to discover it</li>
              <li>Return here to view and progress through your investigations</li>
            </ol>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <h2 className="text-2xl font-bold text-gray-800">Discovered Investigations</h2>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {state.discovered.map((investigation) => (
          <div
            key={investigation.id}
            onClick={() => handleInvestigationClick(investigation)}
            className="p-4 bg-white rounded-lg shadow-md hover:shadow-lg cursor-pointer transition-shadow"
          >
            <h3 className="text-lg font-semibold text-gray-800 mb-2">
              {investigation.title}
            </h3>
            <p className="text-sm text-gray-600 mb-2">
              {investigation.category} • {investigation.challenge_type}
            </p>
            <p className="text-xs text-gray-500 mb-3">{investigation.description}</p>
            <div className="flex justify-between items-center">
              <span className="text-xs text-gray-500">
                Stage {investigation.current_stage} of {investigation.total_stages}
              </span>
              {investigation.completed_at && (
                <span className="text-xs text-green-600 font-semibold">Complete</span>
              )}
            </div>
          </div>
        ))}
      </div>

      <AvailableInvestigations sessionId={sessionId} />
    </div>
  );
}

