import React, { useEffect, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { memoriesApi } from '@/services/api/memories';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import { useToastStore } from '@/store/toastStore';
import type { Memory, MemoryType, SignificanceScore } from '@/types/memories';
import { MemoryCard } from '@/ui/components/memories/MemoryCard';
import { MemoryFilter } from '@/ui/components/memories/MemoryFilter';
import { MemoryStats } from '@/ui/components/memories/MemoryStats';
import { Bookmark } from 'lucide-react';
import './MemoriesScreen.css';

export function MemoriesScreen() {
  const navigate = useNavigate();
  const { sessionId } = useParams<{ sessionId: string }>();
  const { showToast } = useToastStore();
  
  const [memories, setMemories] = useState<Memory[]>([]);
  const [stats, setStats] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [filters, setFilters] = useState<{
    memory_type?: MemoryType;
    significance_score?: SignificanceScore;
  }>({});

  useEffect(() => {
    if (sessionId) {
      loadMemories();
      loadStats();
    }
  }, [sessionId, filters]);

  const loadMemories = async () => {
    if (!sessionId) return;
    
    setIsLoading(true);
    setError(null);
    try {
      const response = await memoriesApi.getMemories(sessionId, {
        memory_type: filters.memory_type,
        significance_score: filters.significance_score,
      });
      setMemories(response.memories);
    } catch (err: any) {
      setError(err.message || 'Failed to load memories');
      showToast('Failed to load memories', 'error');
    } finally {
      setIsLoading(false);
    }
  };

  const loadStats = async () => {
    if (!sessionId) return;
    
    try {
      const statsData = await memoriesApi.getMemoryStats(sessionId);
      setStats(statsData);
    } catch (err: any) {
      console.error('Failed to load memory stats:', err);
    }
  };

  const handleDelete = async (memoryId: string) => {
    if (!sessionId) return;
    
    try {
      await memoriesApi.deleteMemory(sessionId, memoryId);
      showToast('Memory deleted', 'success');
      loadMemories();
      loadStats();
    } catch (err: any) {
      showToast('Failed to delete memory', 'error');
    }
  };

  if (isLoading && memories.length === 0) {
    return (
      <div className="memories-screen">
        <div className="memories-screen-loading">
          <LoadingSpinner size="lg" />
        </div>
      </div>
    );
  }

  return (
    <div className="memories-screen">
      <header className="memories-screen-header">
        <div className="memories-screen-header-content">
          <Button variant="text" onClick={() => navigate(`/game/${sessionId}`)}>
            ← Back to Game
          </Button>
          <div className="memories-screen-title-group">
            <Bookmark className="memories-screen-icon" />
            <h1 className="memories-screen-title">Memories</h1>
          </div>
        </div>
      </header>

      {error && (
        <div className="memories-screen-error">
          <ErrorMessage message={error} />
        </div>
      )}

      <main className="memories-screen-main">
        {stats && (
          <div className="memories-screen-stats">
            <MemoryStats stats={stats} />
          </div>
        )}

        <div className="memories-screen-filters">
          <MemoryFilter
            filters={filters}
            onFilterChange={setFilters}
          />
        </div>

        <div className="memories-screen-content">
          {memories.length === 0 ? (
            <div className="memories-screen-empty">
              <Bookmark className="memories-screen-empty-icon" />
              <p className="memories-screen-empty-text">
                No memories yet. Special moments from your journey will appear here.
              </p>
            </div>
          ) : (
            <div className="memories-screen-grid">
              {memories.map((memory) => (
                <MemoryCard
                  key={memory.id}
                  memory={memory}
                  onDelete={handleDelete}
                />
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  );
}

