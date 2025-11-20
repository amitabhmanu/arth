export interface ConsequenceEffect {
  regionId: string;
  locationId?: string;
  changes: Record<string, any>;
}

export interface Consequence {
  id: string;
  type: 'immediate' | 'short_term' | 'long_term' | 'ripple';
  trigger: string;
  effects: ConsequenceEffect[];
  scheduledFor?: string; // ISO timestamp for delayed consequences
}

export interface WorldStateData {
  globalState: Record<string, any>;
  consequenceQueue: Consequence[];
  lastUpdated: string;
}

export interface StateHistoryEntry {
  id: string;
  changeType: string;
  previousState: Record<string, any> | null;
  newState: Record<string, any>;
  trigger: string;
  createdAt: string;
}

