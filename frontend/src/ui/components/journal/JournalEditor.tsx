import React, { useState, useEffect, useRef } from 'react';
import { Button } from '@/ui/components/common/Button';
import { Input } from '@/ui/components/common/Input';
import { Tooltip } from '@/ui/components/common/Tooltip';

interface JournalEditorProps {
  initialTitle?: string;
  initialContent?: string;
  initialCategory?: string;
  initialTags?: string[];
  onSave: (data: {
    title: string;
    content: string;
    category?: string;
    tags?: string[];
  }) => Promise<void>;
  onCancel?: () => void;
  isLoading?: boolean;
}

export function JournalEditor({
  initialTitle = '',
  initialContent = '',
  initialCategory = '',
  initialTags = [],
  onSave,
  onCancel,
  isLoading = false
}: JournalEditorProps) {
  const [title, setTitle] = useState(initialTitle);
  const [content, setContent] = useState(initialContent);
  const [category, setCategory] = useState(initialCategory);
  const [tags, setTags] = useState(initialTags.join(', '));
  const [isDraftSaved, setIsDraftSaved] = useState(false);
  const [lastSaved, setLastSaved] = useState<Date | null>(null);
  const autoSaveTimerRef = useRef<NodeJS.Timeout | null>(null);
  const draftKeyRef = useRef<string>(`journal-draft-${Date.now()}`);

  // Load draft on mount
  useEffect(() => {
    try {
      const savedDraft = localStorage.getItem(draftKeyRef.current);
      if (savedDraft) {
        const draft = JSON.parse(savedDraft);
        if (draft.title || draft.content) {
          // Only load if editor is empty
          if (!initialTitle && !initialContent) {
            setTitle(draft.title || '');
            setContent(draft.content || '');
            setCategory(draft.category || '');
            setTags(draft.tags?.join(', ') || '');
          }
        }
      }
    } catch (err) {
      // Ignore localStorage errors
    }
  }, [initialTitle, initialContent]);

  // Auto-save to localStorage every 30 seconds
  useEffect(() => {
    if (title || content) {
      if (autoSaveTimerRef.current) {
        clearTimeout(autoSaveTimerRef.current);
      }

      autoSaveTimerRef.current = setTimeout(() => {
        try {
          const tagsArray = tags.split(',').map(t => t.trim()).filter(t => t.length > 0);
          const draft = {
            title,
            content,
            category: category || undefined,
            tags: tagsArray
          };
          localStorage.setItem(draftKeyRef.current, JSON.stringify(draft));
          setIsDraftSaved(true);
          setLastSaved(new Date());
          setTimeout(() => setIsDraftSaved(false), 2000);
        } catch (err) {
          // Ignore localStorage errors
        }
      }, 30000);
    }

    return () => {
      if (autoSaveTimerRef.current) {
        clearTimeout(autoSaveTimerRef.current);
      }
    };
  }, [title, content, category, tags]);

  // Save draft on blur
  const handleBlur = () => {
    if (title || content) {
      try {
        const tagsArray = tags.split(',').map(t => t.trim()).filter(t => t.length > 0);
        const draft = {
          title,
          content,
          category: category || undefined,
          tags: tagsArray
        };
        localStorage.setItem(draftKeyRef.current, JSON.stringify(draft));
        setLastSaved(new Date());
      } catch (err) {
        // Ignore localStorage errors
      }
    }
  };

  // Clear draft on successful save
  const handleSave = async () => {
    const tagsArray = tags.split(',').map(t => t.trim()).filter(t => t.length > 0);
    await onSave({
      title,
      content,
      category: category || undefined,
      tags: tagsArray
    });
    // Clear draft after successful save
    try {
      localStorage.removeItem(draftKeyRef.current);
      setIsDraftSaved(false);
      setLastSaved(null);
    } catch (err) {
      // Ignore localStorage errors
    }
  };

  // Keyboard shortcut: Ctrl+S / Cmd+S to save
  useEffect(() => {
    const handleKeyDown = (e: KeyboardEvent) => {
      if ((e.ctrlKey || e.metaKey) && e.key === 's') {
        e.preventDefault();
        if (title && content) {
          handleSave();
        }
      }
    };

    window.addEventListener('keydown', handleKeyDown);
    return () => window.removeEventListener('keydown', handleKeyDown);
  }, [title, content, category, tags]);

  const handleTitleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setTitle(e.target.value);
  };

  const handleContentChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setContent(e.target.value);
  };

  const handleCategoryChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    setCategory(e.target.value);
  };

  const handleTagsChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setTags(e.target.value);
  };

  const categories = [
    { value: '', label: 'None' },
    { value: 'dialogue', label: 'Dialogue' },
    { value: 'choice', label: 'Choice' },
    { value: 'reflection', label: 'Reflection' },
    { value: 'insight', label: 'Insight' },
    { value: 'synthesis', label: 'Synthesis' }
  ];

  return (
    <div className="space-y-4">
      <div>
        <label htmlFor="journal-title" className="block text-sm font-medium text-gray-700 mb-1">
          Title
        </label>
        <Input
          id="journal-title"
          type="text"
          value={title}
          onChange={handleTitleChange}
          onBlur={handleBlur}
          placeholder="Entry title..."
          className="w-full"
          aria-required="true"
          aria-invalid={!title && title.length === 0 ? "false" : undefined}
          aria-describedby="title-help"
        />
        <p id="title-help" className="sr-only">Enter a title for your journal entry</p>
      </div>

      <div>
        <label htmlFor="journal-content" className="block text-sm font-medium text-gray-700 mb-1">
          Content
        </label>
        <textarea
          id="journal-content"
          value={content}
          onChange={handleContentChange}
          onBlur={handleBlur}
          placeholder="Write your thoughts..."
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-gray-500 min-h-[200px]"
          rows={10}
          aria-required="true"
          aria-invalid={!content && content.length === 0 ? "false" : undefined}
          aria-describedby="content-help"
        />
        <p id="content-help" className="sr-only">Write the content of your journal entry</p>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
        <div>
          <label htmlFor="journal-category" className="block text-sm font-medium text-gray-700 mb-1">
            Category
          </label>
          <select
            id="journal-category"
            value={category}
            onChange={handleCategoryChange}
            onBlur={handleBlur}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-gray-500"
            aria-describedby="category-help"
          >
            {categories.map(cat => (
              <option key={cat.value} value={cat.value}>{cat.label}</option>
            ))}
          </select>
        </div>

        <div>
          <div className="flex items-center gap-2 mb-1">
            <label htmlFor="journal-tags" className="block text-sm font-medium text-gray-700">
              Tags (comma-separated)
            </label>
            <Tooltip content="Separate multiple tags with commas. Tags help you organize and find entries later." position="right">
              <button
                type="button"
                className="text-gray-400 hover:text-gray-600 focus:outline-none focus:ring-2 focus:ring-blue-500 rounded-full"
                aria-label="Learn more about tags"
              >
                <svg className="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
                  <path fillRule="evenodd" d="M18 10a8 8 0 11-16 0 8 8 0 0116 0zm-8-3a1 1 0 00-.867.5 1 1 0 11-.718-1.713A3 3 0 0113 8a3.001 3.001 0 01-2 2.829V11a1 1 0 11-2 0v-1a1 1 0 011-1 1 1 0 100-2zm0 8a1 1 0 100-2 1 1 0 000 2z" clipRule="evenodd" />
                </svg>
              </button>
            </Tooltip>
          </div>
          <Input
            id="journal-tags"
            type="text"
            value={tags}
            onChange={handleTagsChange}
            onBlur={handleBlur}
            placeholder="tag1, tag2, tag3"
            className="w-full"
            aria-describedby="tags-help"
          />
          <p id="tags-help" className="sr-only">Enter tags separated by commas to categorize your entry</p>
        </div>
      </div>

      <div className="flex justify-between items-center">
        <div className="text-sm text-gray-600">
          {isDraftSaved && lastSaved && (
            <span role="status" aria-live="polite">Draft saved {lastSaved.toLocaleTimeString()}</span>
          )}
        </div>
        <div className="flex gap-2">
          {onCancel && (
            <Button variant="secondary" onClick={onCancel} disabled={isLoading}>
              Cancel
            </Button>
          )}
          <Button onClick={handleSave} isLoading={isLoading} disabled={!title || !content}>
            Save Entry
          </Button>
        </div>
      </div>
    </div>
  );
}

