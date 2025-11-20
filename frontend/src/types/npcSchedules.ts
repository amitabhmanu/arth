export interface NPCRoutine {
  morning?: {
    region_id: string | null;
    location_id: string | null;
    activity: string;
  };
  afternoon?: {
    region_id: string | null;
    location_id: string | null;
    activity: string;
  };
  evening?: {
    region_id: string | null;
    location_id: string | null;
    activity: string;
  };
  night?: {
    region_id: string | null;
    location_id: string | null;
    activity: string;
  };
}

export interface NPCLocation {
  npc_id: string;
  npc_name?: string;
  npc_type?: string;
  current_phase: string;
  region_id: string | null;
  location_id: string | null;
  activity: string;
  is_available: boolean;
  schedule_id?: string;
}

export interface NPCLocationsResponse {
  current_phase: string;
  npc_locations: Record<string, NPCLocation>;
  total_npcs: number;
  available_npcs: number;
}

export interface InitializeScheduleResponse {
  npc_id: string;
  npc_name: string;
  npc_type: string;
  routine: NPCRoutine;
  current_location: string | null;
}

