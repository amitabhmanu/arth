import React, { useState, useEffect } from 'react';
import { investigationsApi } from '@/services/api/investigations';
import type { InvestigationDefinition } from '@/types/investigations';
import { Button } from '@/ui/components/common/Button';
import { useToastStore } from '@/store/toastStore';
import './AvailableInvestigations.css';

interface AvailableInvestigationsProps {
  sessionId: string;
  onInvestigationDiscovered?: () => void;
}

export function AvailableInvestigations({ sessionId, onInvestigationDiscovered }: AvailableInvestigationsProps) {
  const [available, setAvailable] = useState<InvestigationDefinition[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [requestingHints, setRequestingHints] = useState<Set<string>>(new Set());
  const [hints, setHints] = useState<Record<string, string>>({});
  const { showToast } = useToastStore();

  useEffect(() => {
    loadAvailable();
  }, [sessionId]);

  const loadAvailable = async () => {
    setIsLoading(true);
    try {
      const data = await investigationsApi.getAvailable(sessionId);
      setAvailable(data);
    } catch (err) {
      console.error('Failed to load available investigations:', err);
    } finally {
      setIsLoading(false);
    }
  };

  const handleRequestHint = async (investigationId: string, hintLevel: 'subtle' | 'moderate' | 'explicit' = 'moderate') => {
    setRequestingHints((prev) => new Set([...prev, investigationId]));
    try {
      const result = await investigationsApi.generateHint(sessionId, investigationId, hintLevel);
      setHints((prev) => ({ ...prev, [investigationId]: result.hint }));
      showToast(result.message || 'Hint generated', 'info');
    } catch (err: any) {
      showToast(err.message || 'Failed to generate hint', 'error');
    } finally {
      setRequestingHints((prev) => {
        const next = new Set(prev);
        next.delete(investigationId);
        return next;
      });
    }
  };

  const handleRecordAttempt = async (investigationId: string, attemptType: string) => {
    try {
      const result = await investigationsApi.recordDiscoveryAttempt(
        sessionId,
        investigationId,
        attemptType,
        { timestamp: new Date().toISOString() }
      );
      showToast(result.message || 'Discovery attempt recorded', 'info');
      if (result.hint_provided) {
        // Reload available to potentially show new hints
        await loadAvailable();
      }
    } catch (err: any) {
      showToast(err.message || 'Failed to record attempt', 'error');
    }
  };

  if (isLoading) {
    return <div className="available-investigations-loading">Loading available investigations...</div>;
  }

  if (available.length === 0) {
    return null;
  }

  return (
    <div className="available-investigations">
      <h2 className="available-investigations-title">Available Investigations</h2>
      <p className="available-investigations-description">
        These investigations can be discovered through exploration. Request hints to guide your discovery.
      </p>
      <div className="available-investigations-grid">
        {available.map((investigation) => (
          <div key={investigation.id} className="available-investigation-card">
            <h3 className="available-investigation-title">{investigation.title}</h3>
            <p className="available-investigation-description">{investigation.description}</p>
            <div className="available-investigation-meta">
              <span className="available-investigation-category">{investigation.category}</span>
              <span className="available-investigation-type">{investigation.challenge_type}</span>
            </div>
            {hints[investigation.id] && (
              <div className="available-investigation-hint">
                <strong>Hint:</strong> {hints[investigation.id]}
              </div>
            )}
            <div className="available-investigation-actions">
              <Button
                onClick={() => handleRequestHint(investigation.id, 'subtle')}
                variant="secondary"
                size="small"
                disabled={requestingHints.has(investigation.id)}
              >
                {requestingHints.has(investigation.id) ? 'Requesting...' : 'Subtle Hint'}
              </Button>
              <Button
                onClick={() => handleRequestHint(investigation.id, 'moderate')}
                variant="secondary"
                size="small"
                disabled={requestingHints.has(investigation.id)}
              >
                {requestingHints.has(investigation.id) ? 'Requesting...' : 'Moderate Hint'}
              </Button>
              <Button
                onClick={() => handleRequestHint(investigation.id, 'explicit')}
                variant="secondary"
                size="small"
                disabled={requestingHints.has(investigation.id)}
              >
                {requestingHints.has(investigation.id) ? 'Requesting...' : 'Explicit Hint'}
              </Button>
              <Button
                onClick={() => handleRecordAttempt(investigation.id, 'attempt')}
                variant="text"
                size="small"
              >
                Record Attempt
              </Button>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

