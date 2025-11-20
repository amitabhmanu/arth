export type MemoryType = 'dialogue' | 'location' | 'event' | 'reflection' | 'achievement' | 'creation';
export type SignificanceScore = 'low' | 'normal' | 'high' | 'profound';
export type SourceType = 'mentor' | 'location' | 'event' | 'creation' | 'achievement' | null;

export interface Memory {
  id: string;
  title: string;
  description: string;
  memory_type: MemoryType;
  source_id: string | null;
  source_type: SourceType;
  context: Record<string, any>;
  metadata: Record<string, any>;
  significance_score: SignificanceScore;
  created_at: string;
  updated_at?: string;
}

export interface CreateMemoryRequest {
  title: string;
  description: string;
  memory_type: MemoryType;
  source_id?: string | null;
  source_type?: SourceType;
  context?: Record<string, any>;
  metadata?: Record<string, any>;
  significance_score?: SignificanceScore;
}

export interface UpdateMemoryRequest {
  title?: string;
  description?: string;
  significance_score?: SignificanceScore;
  metadata?: Record<string, any>;
}

export interface MemoryStats {
  total_memories: number;
  by_type: Record<MemoryType, number>;
  by_significance: Record<SignificanceScore, number>;
}

export interface MemoriesResponse {
  memories: Memory[];
  total: number;
}

