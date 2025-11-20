import React, { useState } from 'react';
import { Button } from '@/ui/components/common/Button';
import { Input } from '@/ui/components/common/Input';
import type { CreateNPCRequest } from '@/services/api/npcs';

interface NPCEditorProps {
  onSave: (data: CreateNPCRequest) => Promise<void>;
  onCancel?: () => void;
  isLoading?: boolean;
  availableRegions?: Array<{ id: string; name: string }>;
}

export function NPCEditor({
  onSave,
  onCancel,
  isLoading = false,
  availableRegions = []
}: NPCEditorProps) {
  const [npcId, setNpcId] = useState('');
  const [name, setName] = useState('');
  const [npcType, setNpcType] = useState('');
  const [regionId, setRegionId] = useState('');
  const [locationId, setLocationId] = useState('');
  const [errors, setErrors] = useState<{ npcId?: string; name?: string; npcType?: string }>({});

  const validate = () => {
    const newErrors: typeof errors = {};
    if (!npcId.trim()) newErrors.npcId = 'NPC ID is required (e.g., merchant_1, scholar_2)';
    if (!name.trim()) newErrors.name = 'Name is required';
    if (!npcType) newErrors.npcType = 'NPC type is required';
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSave = async () => {
    if (!validate()) return;
    
    await onSave({
      npc_id: npcId.trim(),
      name: name.trim(),
      npc_type: npcType,
      region_id: regionId || undefined,
      location_id: locationId || undefined
    });
  };

  const npcTypes = [
    { value: '', label: 'Select Type' },
    { value: 'merchant', label: 'Merchant' },
    { value: 'scholar', label: 'Scholar' },
    { value: 'traveler', label: 'Traveler' },
    { value: 'guardian', label: 'Guardian' },
    { value: 'artisan', label: 'Artisan' },
    { value: 'philosopher', label: 'Philosopher' },
    { value: 'monk', label: 'Monk' },
    { value: 'noble', label: 'Noble' },
    { value: 'commoner', label: 'Commoner' }
  ];

  const isFormValid = npcId.trim() && name.trim() && npcType;

  return (
    <div className="space-y-4">
      <div>
        <label htmlFor="npc-id" className="block text-sm font-medium text-gray-700 mb-1">
          NPC ID <span className="text-red-500">*</span>
        </label>
        <Input
          id="npc-id"
          type="text"
          value={npcId}
          onChange={(e) => setNpcId(e.target.value)}
          placeholder="e.g., merchant_1, scholar_2"
          className="w-full"
          aria-required="true"
          aria-describedby="npc-id-help"
          aria-invalid={errors.npcId ? 'true' : 'false'}
        />
        {errors.npcId && (
          <p className="text-xs text-red-600 mt-1" role="alert">{errors.npcId}</p>
        )}
        <p id="npc-id-help" className="text-xs text-gray-500 mt-1">
          A unique identifier for this NPC (e.g., merchant_1, scholar_2)
        </p>
      </div>

      <div>
        <label htmlFor="npc-name" className="block text-sm font-medium text-gray-700 mb-1">
          Name <span className="text-red-500">*</span>
        </label>
        <Input
          id="npc-name"
          type="text"
          value={name}
          onChange={(e) => setName(e.target.value)}
          placeholder="Enter the NPC's name..."
          className="w-full"
          aria-required="true"
          aria-describedby="npc-name-help"
          aria-invalid={errors.name ? 'true' : 'false'}
        />
        {errors.name && (
          <p className="text-xs text-red-600 mt-1" role="alert">{errors.name}</p>
        )}
        <p id="npc-name-help" className="text-xs text-gray-500 mt-1">
          The display name for this NPC
        </p>
      </div>

      <div>
        <label htmlFor="npc-type" className="block text-sm font-medium text-gray-700 mb-1">
          NPC Type <span className="text-red-500">*</span>
        </label>
        <select
          id="npc-type"
          value={npcType}
          onChange={(e) => setNpcType(e.target.value)}
          className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-gray-500"
          aria-required="true"
          aria-describedby="npc-type-help"
          aria-invalid={errors.npcType ? 'true' : 'false'}
        >
          {npcTypes.map(type => (
            <option key={type.value} value={type.value}>{type.label}</option>
          ))}
        </select>
        {errors.npcType && (
          <p className="text-xs text-red-600 mt-1" role="alert">{errors.npcType}</p>
        )}
        <p id="npc-type-help" className="text-xs text-gray-500 mt-1">
          Choose the type of NPC
        </p>
      </div>

      {availableRegions.length > 0 && (
        <div>
          <label htmlFor="npc-region" className="block text-sm font-medium text-gray-700 mb-1">
            Region (Optional)
          </label>
          <select
            id="npc-region"
            value={regionId}
            onChange={(e) => setRegionId(e.target.value)}
            className="w-full px-3 py-2 border border-gray-300 rounded-md focus:outline-none focus:ring-2 focus:ring-gray-500"
            aria-describedby="npc-region-help"
          >
            <option value="">No specific region</option>
            {availableRegions.map(region => (
              <option key={region.id} value={region.id}>{region.name}</option>
            ))}
          </select>
          <p id="npc-region-help" className="text-xs text-gray-500 mt-1">
            Optionally assign this NPC to a specific region
          </p>
        </div>
      )}

      <div>
        <label htmlFor="npc-location" className="block text-sm font-medium text-gray-700 mb-1">
          Location ID (Optional)
        </label>
        <Input
          id="npc-location"
          type="text"
          value={locationId}
          onChange={(e) => setLocationId(e.target.value)}
          placeholder="e.g., temple_garden, market_square"
          className="w-full"
          aria-describedby="npc-location-help"
        />
        <p id="npc-location-help" className="text-xs text-gray-500 mt-1">
          Optionally assign this NPC to a specific location within a region
        </p>
      </div>

      <div className="flex justify-end gap-2 pt-4 border-t border-gray-200">
        {onCancel && (
          <Button variant="secondary" onClick={onCancel} disabled={isLoading}>
            Cancel
          </Button>
        )}
        <Button onClick={handleSave} isLoading={isLoading} disabled={!isFormValid || isLoading}>
          Create NPC
        </Button>
      </div>
    </div>
  );
}

