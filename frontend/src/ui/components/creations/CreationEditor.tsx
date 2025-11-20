import React, { useState } from 'react';
import { Button } from '@/ui/components/common/Button';
import { Input } from '@/ui/components/common/Input';
import type { CreateCreationRequest } from '@/services/api/creations';

interface CreationEditorProps {
  initialType?: string;
  initialTitle?: string;
  initialDescription?: string;
  onSave: (data: CreateCreationRequest) => Promise<void>;
  onCancel?: () => void;
  isLoading?: boolean;
}

export function CreationEditor({
  initialType = '',
  initialTitle = '',
  initialDescription = '',
  onSave,
  onCancel,
  isLoading = false
}: CreationEditorProps) {
  const [creationType, setCreationType] = useState(initialType);
  const [title, setTitle] = useState(initialTitle);
  const [description, setDescription] = useState(initialDescription);

  const handleSave = async () => {
    await onSave({
      creation_type: creationType,
      title,
      description
    });
  };

  const creationTypes = [
    { value: '', label: 'Select Type' },
    { value: 'art', label: 'Art' },
    { value: 'writing', label: 'Writing' },
    { value: 'structure', label: 'Structure' },
    { value: 'teaching', label: 'Teaching' },
    { value: 'garden', label: 'Garden' },
    { value: 'music', label: 'Music' }
  ];

  const isFormValid = creationType && title.trim() && description.trim();

  return (
    <div className="space-y-4">
      <div>
        <label htmlFor="creation-type" className="block text-sm font-medium text-gray-700 mb-1">
          Creation Type <span className="text-red-500">*</span>
        </label>
        <select
          id="creation-type"
          value={creationType}
          onChange={(e) => setCreationType(e.target.value)}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-gray-500"
          aria-required="true"
          aria-describedby="type-help"
        >
          {creationTypes.map(type => (
            <option key={type.value} value={type.value}>{type.label}</option>
          ))}
        </select>
        <p id="type-help" className="text-xs text-gray-500 mt-1">
          Choose the type of creation you want to make
        </p>
      </div>

      <div>
        <label htmlFor="creation-title" className="block text-sm font-medium text-gray-700 mb-1">
          Title <span className="text-red-500">*</span>
        </label>
        <Input
          id="creation-title"
          type="text"
          value={title}
          onChange={(e) => setTitle(e.target.value)}
          placeholder="Enter a title for your creation..."
          className="w-full"
          aria-required="true"
          aria-describedby="title-help"
        />
        <p id="title-help" className="text-xs text-gray-500 mt-1">
          Give your creation a meaningful title
        </p>
      </div>

      <div>
        <label htmlFor="creation-description" className="block text-sm font-medium text-gray-700 mb-1">
          Description <span className="text-red-500">*</span>
        </label>
        <textarea
          id="creation-description"
          value={description}
          onChange={(e) => setDescription(e.target.value)}
          placeholder="Describe your creation... What is it? What does it represent? What inspired it?"
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-gray-500 min-h-[200px]"
          rows={8}
          aria-required="true"
          aria-describedby="description-help"
        />
        <p id="description-help" className="text-xs text-gray-500 mt-1">
          Describe your creation in detail. This will help others understand its meaning and impact.
        </p>
      </div>

      <div className="flex justify-end gap-2 pt-4 border-t border-gray-200">
        {onCancel && (
          <Button variant="secondary" onClick={onCancel} disabled={isLoading}>
            Cancel
          </Button>
        )}
        <Button onClick={handleSave} isLoading={isLoading} disabled={!isFormValid}>
          Create
        </Button>
      </div>
    </div>
  );
}

