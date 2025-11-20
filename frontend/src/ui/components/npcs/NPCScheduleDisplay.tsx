import React, { useEffect, useState } from 'react';
import { npcSchedulesApi } from '@/services/api/npcSchedules';
import { useTimeOfDayStore } from '@/store/timeOfDayStore';
import type { NPCLocation } from '@/types/npcSchedules';
import { MapPin, Clock, Users } from 'lucide-react';
import './NPCScheduleDisplay.css';

interface NPCScheduleDisplayProps {
  sessionId: string;
  regionId?: string;
}

export function NPCScheduleDisplay({ sessionId, regionId }: NPCScheduleDisplayProps) {
  const { currentTime } = useTimeOfDayStore();
  const [locations, setLocations] = useState<Record<string, NPCLocation>>({});
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (sessionId && currentTime) {
      loadLocations();
    }
  }, [sessionId, currentTime?.current_phase, regionId]);

  const loadLocations = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const response = await npcSchedulesApi.getNPCLocations(sessionId, regionId);
      setLocations(response.npc_locations);
    } catch (err: any) {
      setError(err.message || 'Failed to load NPC locations');
    } finally {
      setIsLoading(false);
    }
  };

  if (isLoading) {
    return (
      <div className="npc-schedule-display">
        <div className="npc-schedule-loading">Loading NPC schedules...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="npc-schedule-display">
        <div className="npc-schedule-error">{error}</div>
      </div>
    );
  }

  const availableNPCs = Object.values(locations).filter(loc => loc.is_available);
  const unavailableNPCs = Object.values(locations).filter(loc => !loc.is_available);

  return (
    <div className="npc-schedule-display">
      <div className="npc-schedule-header">
        <div className="npc-schedule-header-content">
          <Clock className="npc-schedule-icon" />
          <h3 className="npc-schedule-title">NPC Schedules</h3>
          {currentTime && (
            <span className="npc-schedule-phase">
              {currentTime.current_phase.charAt(0).toUpperCase() + currentTime.current_phase.slice(1)}
            </span>
          )}
        </div>
        <div className="npc-schedule-stats">
          <span className="npc-schedule-stat">
            <Users size={14} />
            {availableNPCs.length} available
          </span>
        </div>
      </div>

      {availableNPCs.length > 0 && (
        <div className="npc-schedule-section">
          <h4 className="npc-schedule-section-title">Available NPCs</h4>
          <div className="npc-schedule-list">
            {availableNPCs.map((location) => (
              <div key={location.npc_id} className="npc-schedule-item available">
                <div className="npc-schedule-item-header">
                  <span className="npc-schedule-item-name">{location.npc_name || location.npc_id}</span>
                  <span className="npc-schedule-item-type">{location.npc_type}</span>
                </div>
                <div className="npc-schedule-item-location">
                  <MapPin size={14} />
                  <span>
                    {location.region_id}
                    {location.location_id && ` - ${location.location_id}`}
                  </span>
                </div>
                <div className="npc-schedule-item-activity">
                  Activity: {location.activity}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {unavailableNPCs.length > 0 && (
        <div className="npc-schedule-section">
          <h4 className="npc-schedule-section-title">Unavailable NPCs</h4>
          <div className="npc-schedule-list">
            {unavailableNPCs.map((location) => (
              <div key={location.npc_id} className="npc-schedule-item unavailable">
                <div className="npc-schedule-item-header">
                  <span className="npc-schedule-item-name">{location.npc_name || location.npc_id}</span>
                  <span className="npc-schedule-item-type">{location.npc_type}</span>
                </div>
                <div className="npc-schedule-item-activity">
                  {location.activity}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {Object.keys(locations).length === 0 && (
        <div className="npc-schedule-empty">
          <p>No NPCs with schedules found.</p>
        </div>
      )}
    </div>
  );
}

