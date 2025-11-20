export type TimePhase = 'morning' | 'afternoon' | 'evening' | 'night';

export interface TimeOfDayState {
  current_phase: TimePhase;
  day_number: number;
  phase_number: number;
  phase_started_at: string;
  activities_in_phase: Array<{
    type: string;
    data: Record<string, any>;
    timestamp: string;
  }>;
  available_activities: string[];
  phase_description: string;
  next_phase: TimePhase;
  is_last_phase: boolean;
}

export interface AdvancePhaseResponse {
  current_phase: TimePhase;
  day_number: number;
  phase_number: number;
  phase_started_at: string;
  available_activities: string[];
  phase_description: string;
  is_new_day: boolean;
}

