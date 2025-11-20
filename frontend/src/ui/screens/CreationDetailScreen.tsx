import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { 
  getCreation, 
  addCollaborator, 
  evolveCreation, 
  collaborativeEvolve, 
  getEvolutionHistory,
  type Creation,
  type AddCollaboratorRequest,
  type EvolveCreationRequest,
  type CollaborativeEvolveRequest,
  type EvolutionHistory
} from '@/services/api/creations';
import { getMentors, type Mentor } from '@/services/api/mentors';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import { useToastStore } from '@/store/toastStore';
import './CreationDetailScreen.css';

export function CreationDetailScreen() {
  const { sessionId, creationId } = useParams<{ sessionId: string; creationId: string }>();
  const navigate = useNavigate();
  const { showToast } = useToastStore();
  const [creation, setCreation] = useState<Creation | null>(null);
  const [evolutionHistory, setEvolutionHistory] = useState<EvolutionHistory | null>(null);
  const [mentors, setMentors] = useState<Mentor[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [showAddCollaborator, setShowAddCollaborator] = useState(false);
  const [showEvolve, setShowEvolve] = useState(false);
  const [showCollaborativeEvolve, setShowCollaborativeEvolve] = useState(false);
  const [selectedCollaborator, setSelectedCollaborator] = useState<string>('');
  const [collaboratorContribution, setCollaboratorContribution] = useState('');
  const [evolutionDescription, setEvolutionDescription] = useState('');
  const [evolutionType, setEvolutionType] = useState<'minor' | 'major'>('minor');
  const [isSubmitting, setIsSubmitting] = useState(false);

  useEffect(() => {
    if (sessionId && creationId) {
      loadCreation();
      loadEvolutionHistory();
      loadMentors();
    }
  }, [sessionId, creationId]);

  const loadCreation = async () => {
    if (!sessionId || !creationId) return;
    setIsLoading(true);
    setError(null);
    try {
      const data = await getCreation(sessionId, creationId);
      setCreation(data);
    } catch (err: any) {
      setError(err.message || 'Failed to load creation');
    } finally {
      setIsLoading(false);
    }
  };

  const loadEvolutionHistory = async () => {
    if (!sessionId || !creationId) return;
    try {
      const data = await getEvolutionHistory(sessionId, creationId);
      setEvolutionHistory(data);
    } catch (err) {
      console.error('Failed to load evolution history:', err);
    }
  };

  const loadMentors = async () => {
    try {
      const data = await getMentors();
      setMentors(data);
    } catch (err) {
      console.error('Failed to load mentors:', err);
    }
  };

  const handleAddCollaborator = async () => {
    if (!sessionId || !creationId || !selectedCollaborator) return;
    setIsSubmitting(true);
    try {
      const request: AddCollaboratorRequest = {
        collaborator_id: selectedCollaborator,
        collaborator_type: 'mentor',
        contribution_description: collaboratorContribution || undefined
      };
      const updated = await addCollaborator(sessionId, creationId, request);
      setCreation(updated);
      setShowAddCollaborator(false);
      setSelectedCollaborator('');
      setCollaboratorContribution('');
      showToast('Collaborator added successfully', 'success');
    } catch (err: any) {
      showToast(err.message || 'Failed to add collaborator', 'error');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleEvolve = async () => {
    if (!sessionId || !creationId || !evolutionDescription.trim()) return;
    setIsSubmitting(true);
    try {
      const request: EvolveCreationRequest = {
        evolution_description: evolutionDescription,
        evolution_type: evolutionType
      };
      const updated = await evolveCreation(sessionId, creationId, request);
      setCreation(updated);
      await loadEvolutionHistory();
      setShowEvolve(false);
      setEvolutionDescription('');
      setEvolutionType('minor');
      showToast('Creation evolved successfully', 'success');
    } catch (err: any) {
      showToast(err.message || 'Failed to evolve creation', 'error');
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleCollaborativeEvolve = async () => {
    if (!sessionId || !creationId || !selectedCollaborator || !collaboratorContribution.trim()) return;
    setIsSubmitting(true);
    try {
      const request: CollaborativeEvolveRequest = {
        collaborator_id: selectedCollaborator,
        contribution: collaboratorContribution
      };
      const updated = await collaborativeEvolve(sessionId, creationId, request);
      setCreation(updated);
      await loadEvolutionHistory();
      setShowCollaborativeEvolve(false);
      setSelectedCollaborator('');
      setCollaboratorContribution('');
      showToast('Creation evolved through collaboration', 'success');
    } catch (err: any) {
      showToast(err.message || 'Failed to collaboratively evolve creation', 'error');
    } finally {
      setIsSubmitting(false);
    }
  };

  if (isLoading) {
    return (
      <div className="creation-detail-screen">
        <div className="creation-detail-loading">
          <LoadingSpinner size="lg" />
        </div>
      </div>
    );
  }

  if (error || !creation) {
    return (
      <div className="creation-detail-screen">
        <ErrorMessage message={error || 'Creation not found'} />
        <Button onClick={() => navigate(`/creations/${sessionId}`)}>Back to Creations</Button>
      </div>
    );
  }

  return (
    <div className="creation-detail-screen">
      <header className="creation-detail-header">
        <Button variant="text" onClick={() => navigate(`/creations/${sessionId}`)}>
          ← Back to Creations
        </Button>
        <h1 className="creation-detail-title">{creation.title}</h1>
      </header>

      <main className="creation-detail-main">
        <div className="creation-detail-content">
          <div className="creation-detail-section">
            <h2>Description</h2>
            <p>{creation.description}</p>
          </div>

          <div className="creation-detail-section">
            <div className="creation-detail-meta">
              <span className="creation-detail-type">{creation.creation_type}</span>
              {creation.version && (
                <span className="creation-detail-version">Version {creation.version}</span>
              )}
              {creation.impact_score > 0 && (
                <span className="creation-detail-impact">Impact: {creation.impact_score.toFixed(1)}</span>
              )}
              <span className="creation-detail-status">{creation.released}</span>
            </div>
          </div>

          {creation.collaborators && creation.collaborators.length > 0 && (
            <div className="creation-detail-section">
              <h2>Collaborators</h2>
              <div className="creation-detail-collaborators">
                {creation.collaborators.map((collab, idx) => (
                  <div key={idx} className="creation-detail-collaborator">
                    <div className="collaborator-header">
                      <span className="collaborator-id">{collab.collaborator_id}</span>
                      <span className="collaborator-type">{collab.collaborator_type}</span>
                    </div>
                    {collab.contribution && (
                      <p className="collaborator-contribution">{collab.contribution}</p>
                    )}
                    <span className="collaborator-date">
                      Added {new Date(collab.added_at).toLocaleDateString()}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          {evolutionHistory && evolutionHistory.evolution_history.length > 0 && (
            <div className="creation-detail-section">
              <h2>Evolution History</h2>
              <div className="creation-detail-evolution">
                {evolutionHistory.evolution_history.map((evolution, idx) => (
                  <div key={idx} className="evolution-entry">
                    <div className="evolution-header">
                      <span className="evolution-version">Version {evolution.version}</span>
                      <span className={`evolution-type evolution-type-${evolution.evolution_type}`}>
                        {evolution.evolution_type}
                      </span>
                    </div>
                    <p className="evolution-description">{evolution.evolution_description}</p>
                    {evolution.evolved_by && (
                      <span className="evolution-by">Evolved by: {evolution.evolved_by}</span>
                    )}
                    <span className="evolution-date">
                      {new Date(evolution.evolved_at).toLocaleDateString()}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}

          <div className="creation-detail-actions">
            <Button
              onClick={() => setShowAddCollaborator(!showAddCollaborator)}
              variant="secondary"
            >
              {showAddCollaborator ? 'Cancel' : 'Add Collaborator'}
            </Button>
            <Button
              onClick={() => setShowEvolve(!showEvolve)}
              variant="secondary"
            >
              {showEvolve ? 'Cancel' : 'Evolve Creation'}
            </Button>
            {creation.collaborators && creation.collaborators.length > 0 && (
              <Button
                onClick={() => setShowCollaborativeEvolve(!showCollaborativeEvolve)}
                variant="secondary"
              >
                {showCollaborativeEvolve ? 'Cancel' : 'Collaborative Evolution'}
              </Button>
            )}
          </div>

          {showAddCollaborator && (
            <div className="creation-detail-form">
              <h3>Add Collaborator</h3>
              <select
                value={selectedCollaborator}
                onChange={(e) => setSelectedCollaborator(e.target.value)}
                className="form-select"
              >
                <option value="">Select a mentor...</option>
                {mentors.map((mentor) => (
                  <option key={mentor.id} value={mentor.id}>
                    {mentor.name || mentor.title}
                  </option>
                ))}
              </select>
              <textarea
                value={collaboratorContribution}
                onChange={(e) => setCollaboratorContribution(e.target.value)}
                placeholder="Describe their contribution (optional)"
                className="form-textarea"
                rows={3}
              />
              <Button
                onClick={handleAddCollaborator}
                disabled={!selectedCollaborator || isSubmitting}
                variant="primary"
              >
                {isSubmitting ? 'Adding...' : 'Add Collaborator'}
              </Button>
            </div>
          )}

          {showEvolve && (
            <div className="creation-detail-form">
              <h3>Evolve Creation</h3>
              <select
                value={evolutionType}
                onChange={(e) => setEvolutionType(e.target.value as 'minor' | 'major')}
                className="form-select"
              >
                <option value="minor">Minor Evolution</option>
                <option value="major">Major Evolution</option>
              </select>
              <textarea
                value={evolutionDescription}
                onChange={(e) => setEvolutionDescription(e.target.value)}
                placeholder="Describe how this creation has evolved..."
                className="form-textarea"
                rows={4}
                required
              />
              <Button
                onClick={handleEvolve}
                disabled={!evolutionDescription.trim() || isSubmitting}
                variant="primary"
              >
                {isSubmitting ? 'Evolving...' : 'Evolve'}
              </Button>
            </div>
          )}

          {showCollaborativeEvolve && (
            <div className="creation-detail-form">
              <h3>Collaborative Evolution</h3>
              <select
                value={selectedCollaborator}
                onChange={(e) => setSelectedCollaborator(e.target.value)}
                className="form-select"
              >
                <option value="">Select a collaborator...</option>
                {creation.collaborators?.map((collab) => (
                  <option key={collab.collaborator_id} value={collab.collaborator_id}>
                    {collab.collaborator_id}
                  </option>
                ))}
              </select>
              <textarea
                value={collaboratorContribution}
                onChange={(e) => setCollaboratorContribution(e.target.value)}
                placeholder="Describe the collaborator's contribution to this evolution..."
                className="form-textarea"
                rows={4}
                required
              />
              <Button
                onClick={handleCollaborativeEvolve}
                disabled={!selectedCollaborator || !collaboratorContribution.trim() || isSubmitting}
                variant="primary"
              >
                {isSubmitting ? 'Evolving...' : 'Evolve Collaboratively'}
              </Button>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

