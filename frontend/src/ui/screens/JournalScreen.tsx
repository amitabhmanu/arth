import React, { useEffect, useState, useCallback } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useJournalStore } from '@/store/journalStore';
import { EntryList } from '@/ui/components/journal/EntryList';
import { EntryFilter } from '@/ui/components/journal/EntryFilter';
import { EntrySearch } from '@/ui/components/journal/EntrySearch';
import { JournalEditor } from '@/ui/components/journal/JournalEditor';
import { JournalEntry } from '@/ui/components/journal/JournalEntry';
import { Button } from '@/ui/components/common/Button';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';
import { JournalErrorBoundary } from '@/ui/components/journal/JournalErrorBoundary';
import { ConfirmDialog } from '@/ui/components/common/ConfirmDialog';
import { useToastStore } from '@/store/toastStore';
import type { JournalEntry as JournalEntryType } from '@/types/journal';
import * as journalApi from '@/services/api/journal';
import './JournalScreen.css';

export function JournalScreen() {
  const { sessionId } = useParams<{ sessionId: string }>();
  const navigate = useNavigate();
  const { manager, isLoading, error, loadEntries, createEntry } = useJournalStore();
  const { showToast } = useToastStore();
  const [selectedEntry, setSelectedEntry] = useState<JournalEntryType | null>(null);
  const [isEditing, setIsEditing] = useState(false);
  const [isCreating, setIsCreating] = useState(false);
  const [entryToDelete, setEntryToDelete] = useState<JournalEntryType | null>(null);
  const [filters, setFilters] = useState<{
    entryType?: string;
    category?: string;
    searchQuery?: string;
  }>({});

  const sessionIdValue = sessionId; // TypeScript guard

  useEffect(() => {
    if (sessionIdValue) {
      loadEntries(sessionIdValue, filters);
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [sessionIdValue, filters]);

  // Keyboard shortcuts
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      // Ctrl+S or Cmd+S to save (when editing)
      if ((e.ctrlKey || e.metaKey) && e.key === 's' && isEditing) {
        e.preventDefault();
        // Save logic would go here if we had a save handler
      }
      
      // Ctrl+N or Cmd+N to create new entry
      if ((e.ctrlKey || e.metaKey) && e.key === 'n' && !isCreating && !isEditing) {
        e.preventDefault();
        setIsCreating(true);
      }
      
      // Escape to close editor or cancel
      if (e.key === 'Escape') {
        if (isEditing) {
          setIsEditing(false);
        }
        if (isCreating) {
          setIsCreating(false);
        }
        if (selectedEntry) {
          setSelectedEntry(null);
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [isEditing, isCreating, selectedEntry]);

  const handleEntrySelect = (entry: JournalEntryType) => {
    setSelectedEntry(entry);
    setIsEditing(false);
  };

  const handleCreateEntry = useCallback(async (data: {
    title: string;
    content: string;
    category?: string;
    tags?: string[];
  }) => {
    if (!sessionIdValue) return;
    
    try {
      await createEntry(sessionIdValue, {
        entry_type: 'player',
        ...data
      });
      setIsCreating(false);
      if (sessionIdValue) {
        loadEntries(sessionIdValue, filters);
      }
    } catch (err) {
      // Error is already handled by store
    }
  }, [sessionIdValue, createEntry, loadEntries, filters]);

  const handleDeleteEntry = useCallback(async () => {
    if (!sessionIdValue || !entryToDelete) return;
    
    try {
      const { deleteEntry } = useJournalStore.getState();
      await deleteEntry(sessionIdValue, entryToDelete.id);
      setEntryToDelete(null);
      setSelectedEntry(null);
      if (sessionIdValue) {
        loadEntries(sessionIdValue, filters);
      }
    } catch (err) {
      // Error is already handled by store
    }
  }, [sessionIdValue, entryToDelete, loadEntries, filters]);

  if (!sessionId) {
    return (
      <div className="p-8 text-center text-gray-500">
        <p>No active session. Please start a game session first.</p>
      </div>
    );
  }

  // Safely get entries - manager might be null initially
  const entries = manager ? manager.getEntries(filters) : [];

  return (
    <JournalErrorBoundary>
      <div className="journal-screen">
        <header className="journal-screen-header">
          <div className="journal-screen-header-content">
            <Button variant="text" onClick={() => navigate(`/game/${sessionId}`)}>
              ← Back to Game
            </Button>
            <h1 className="journal-screen-title">Journal</h1>
            <Button onClick={() => setIsCreating(true)} className="ml-auto">
              New Entry
            </Button>
          </div>
        </header>

        {error && (
          <div className="journal-screen-error">
            <ErrorMessage message={error} />
          </div>
        )}

        <main className="journal-screen-main" id="main-content" role="main" aria-label="Journal entries">

          {isCreating ? (
            <div className="journal-screen-create-form">
              <div className="bg-white p-4 sm:p-6 rounded-lg shadow-sm border border-gray-200 mb-6">
                <div className="flex items-center justify-between mb-4">
                  <h2 className="text-lg sm:text-xl font-semibold">Create New Entry</h2>
                  <Button variant="text" onClick={() => setIsCreating(false)}>
                    ×
                  </Button>
                </div>
                <JournalEditor
                  onSave={handleCreateEntry}
                  onCancel={() => setIsCreating(false)}
                  isLoading={isLoading}
                />
              </div>
            </div>
          ) : selectedEntry ? (
            <div className="journal-screen-entry-detail">
              <div className="bg-white p-4 sm:p-6 rounded-lg shadow-sm border border-gray-200 mb-6">
                <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4 mb-4">
                  <h2 className="text-xl sm:text-2xl font-semibold">Entry Details</h2>
                  <div className="flex flex-wrap gap-2 w-full sm:w-auto">
                    <Button variant="secondary" onClick={() => setSelectedEntry(null)} className="flex-1 sm:flex-none">
                      Back to List
                    </Button>
                    <Button variant="secondary" onClick={() => setIsEditing(true)} className="flex-1 sm:flex-none">
                      Edit
                    </Button>
                    <Button
                      variant="secondary"
                      onClick={() => setEntryToDelete(selectedEntry)}
                      className="flex-1 sm:flex-none text-red-600 hover:text-red-700 hover:bg-red-50"
                    >
                      Delete
                    </Button>
                  </div>
                </div>
                <JournalEntry entry={selectedEntry} />
              </div>
            </div>
          ) : (
            <>
              <EntrySearch
                onSearch={(query) => setFilters({ ...filters, searchQuery: query || undefined })}
              />
              <EntryFilter
                entryType={filters.entryType}
                category={filters.category}
                onEntryTypeChange={(type) => setFilters({ ...filters, entryType: type })}
                onCategoryChange={(category) => setFilters({ ...filters, category })}
                onClear={() => setFilters({})}
              />
              {isLoading ? (
                <div className="journal-screen-loading">
                  <LoadingSpinner size="lg" />
                </div>
              ) : (
                <div className="journal-screen-list">
                  <EntryList
                    entries={entries}
                    onEntrySelect={handleEntrySelect}
                    height={600}
                  />
                </div>
              )}
            </>
          )}
        </main>
      </div>
      <ConfirmDialog
        isOpen={!!entryToDelete}
        title="Delete Journal Entry"
        message={`Are you sure you want to delete "${entryToDelete?.title}"? This action cannot be undone.`}
        confirmText="Delete"
        cancelText="Cancel"
        onConfirm={handleDeleteEntry}
        onCancel={() => setEntryToDelete(null)}
        variant="danger"
      />
    </JournalErrorBoundary>
  );
}

