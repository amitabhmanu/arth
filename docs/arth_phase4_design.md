# ARTH Phase 4 - Detailed Design Specification

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Design Phase  
**Phase:** 4 - Journal, Reflection & Synthesis

---

## Table of Contents

1. [Overview](#overview)
2. [System Architecture](#system-architecture)
3. [Database Design](#database-design)
4. [API Specifications](#api-specifications)
5. [Frontend Design](#frontend-design)
6. [Backend Design](#backend-design)
7. [LLM Integration Design](#llm-integration-design)
8. [Data Models & Types](#data-models--types)
9. [UI/UX Specifications](#uiux-specifications)
10. [Content Specifications](#content-specifications)
11. [Error Handling](#error-handling)
12. [Security Design](#security-design)
13. [Testing Specifications](#testing-specifications)
14. [Deployment Specifications](#deployment-specifications)

---

## Overview

### Phase 4 Goals

Phase 4 introduces deep reflection, self-awareness, and the first major synthesis challenge:

1. **Journal System** - Automated and player-written entries tracking the journey
2. **AI-Generated Insights** - Pattern detection, contradiction identification, and growth tracking
3. **Free-Text Reasoning Analysis** - LLM analysis of player's written reasoning for choices
4. **Reflection Prompts** - Thoughtful questions that deepen the philosophical experience
5. **Synthesis Crisis System** - First major conflict between philosophical traditions requiring integration
6. **Pattern Visualization** - Visual representation of player's philosophical evolution
7. **Insight Generation** - Meaningful AI-generated observations about player's journey

### Success Criteria

- ✅ Journal system tracks player journey automatically
- ✅ AI-generated insights feel meaningful and accurate
- ✅ Reflection prompts deepen philosophical engagement
- ✅ First synthesis crisis is compelling and has multiple valid outcomes
- ✅ Free-text reasoning analysis accurately identifies philosophical frameworks
- ✅ Player's philosophical patterns are visible and understandable
- ✅ Journal entries are searchable and filterable
- ✅ ~5-8 hours of playable content
- ✅ Zero critical bugs
- ✅ API response time < 500ms (non-LLM)
- ✅ LLM insight generation < 10s
- ✅ Journal entry creation < 200ms

### Scope Boundaries

**In Scope:**
- Journal entry system (auto-generated and player-written)
- AI insight generation (patterns, contradictions, growth)
- Free-text reasoning analysis for choices
- Reflection prompt system
- First synthesis crisis: "Conflicting Duties"
- Pattern visualization and analysis
- Entry categorization and search
- Philosophical alignment tracking
- Growth tracking over time

**Out of Scope (Future Phases):**
- Multiple synthesis crises (Phase 5)
- Legacy system integration (Phase 5)
- Creation system (Phase 5)
- NPC-to-NPC interactions (Phase 5)
- Advanced visualization features (Phase 5+)

---

## System Architecture

### Phase 4 Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        A[React Frontend<br/>TypeScript]
        A1[UI Components]
        A2[Game Logic Core]
        A3[Zustand Store]
        A4[JournalManager]
        A5[InsightGenerator]
        A6[PatternAnalyzer]
        A7[SynthesisEngine]
        A --> A1
        A --> A2
        A --> A3
        A2 --> A4
        A2 --> A5
        A2 --> A6
        A2 --> A7
    end
    
    subgraph "API Layer"
        B[FastAPI Backend<br/>Python]
        B1[Auth Router]
        B2[Session Router]
        B3[Dialogue Router]
        B4[Relationship Router]
        B5[Profile Router]
        B6[Region Router]
        B7[WorldState Router]
        B8[Time Router]
        B9[Journal Router]
        B10[Insight Router]
        B11[Synthesis Router]
        B --> B1
        B --> B2
        B --> B3
        B --> B4
        B --> B5
        B --> B6
        B --> B7
        B --> B8
        B --> B9
        B --> B10
        B --> B11
    end
    
    subgraph "Service Layer"
        C1[Auth Service]
        C2[Session Service]
        C3[Dialogue Service]
        C4[LLM Service]
        C5[Relationship Service]
        C6[Profile Service]
        C7[Region Service]
        C8[WorldState Service]
        C9[Time Service]
        C10[Journal Service]
        C11[Insight Service]
        C12[Pattern Analysis Service]
        C13[Synthesis Service]
    end
    
    subgraph "Data Layer"
        D1[(PostgreSQL<br/>Game State)]
        D2[(Redis<br/>Cache)]
    end
    
    subgraph "External"
        E1[OpenAI API]
    end
    
    A -->|HTTP| B
    B9 --> C10
    B10 --> C11
    B11 --> C13
    C10 --> C4
    C11 --> C4
    C11 --> C12
    C13 --> C4
    C10 --> D1
    C11 --> D1
    C13 --> D1
    C4 --> E1
    C4 --> D2
```

### Technology Stack

**Frontend:**
- React 18.2+ (unchanged from Phase 3)
- TypeScript 5.0+ (unchanged)
- Vite 5.0+ (unchanged)
- React Router 6.0+ (unchanged)
- Zustand 4.0+ (unchanged)
- Axios 1.0+ (unchanged)
- CSS Modules / Tailwind CSS (unchanged)
- **New:** Rich text editor library (e.g., Lexical, Draft.js, or Slate) for journal entries
- **New:** Chart/visualization library (e.g., Recharts, Victory, or D3.js) for pattern visualization

**Backend:**
- Python 3.11+ (unchanged)
- FastAPI 0.104+ (unchanged)
- SQLAlchemy 2.0+ (unchanged)
- Alembic (unchanged)
- Pydantic 2.0+ (unchanged)
- python-jose (unchanged)
- passlib (unchanged)
- openai (unchanged)

**Database:**
- PostgreSQL 15+ (unchanged)
- Redis 7+ (unchanged)

**New Components:**
- Journal entry management system
- AI insight generation engine
- Pattern detection and analysis system
- Reasoning analysis system
- Synthesis crisis engine
- Reflection prompt system

---

## Database Design

### Phase 4 Schema

```mermaid
erDiagram
    GAME_SESSION ||--o{ JOURNAL_ENTRY : has
    GAME_SESSION ||--o{ INSIGHT : has
    GAME_SESSION ||--o{ PATTERN_ANALYSIS : has
    GAME_SESSION ||--o{ SYNTHESIS_CRISIS : has
    JOURNAL_ENTRY ||--o{ REFLECTION_PROMPT : triggers
    INSIGHT ||--o{ INSIGHT_TAG : has
    PATTERN_ANALYSIS ||--o{ PATTERN_POINT : contains
    
    GAME_SESSION {
        uuid id PK
        uuid user_id FK
        string session_name
        json game_state
        string current_mentor_id
        string current_region_id
        timestamp created_at
        timestamp updated_at
        timestamp last_played_at
    }
    
    JOURNAL_ENTRY {
        uuid id PK
        uuid session_id FK
        string entry_type
        string title
        text content
        json metadata
        json tags
        string category
        timestamp created_at
        timestamp updated_at
    }
    
    REFLECTION_PROMPT {
        uuid id PK
        uuid journal_entry_id FK
        string prompt_text
        text player_response
        boolean answered
        timestamp created_at
        timestamp answered_at
    }
    
    INSIGHT {
        uuid id PK
        uuid session_id FK
        string insight_type
        text insight_text
        json supporting_data
        json tags
        float confidence_score
        timestamp generated_at
        timestamp viewed_at
    }
    
    PATTERN_ANALYSIS {
        uuid id PK
        uuid session_id FK
        string pattern_type
        json pattern_data
        json visualization_data
        timestamp analyzed_at
        timestamp updated_at
    }
    
    SYNTHESIS_CRISIS {
        uuid id PK
        uuid session_id FK
        string crisis_id
        string crisis_type
        json crisis_state
        json conflicting_philosophies
        json player_resolution
        timestamp triggered_at
        timestamp resolved_at
    }
```

### New Database Tables

#### journal_entries

```sql
CREATE TABLE journal_entries (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
    entry_type VARCHAR(50) NOT NULL, -- 'auto', 'player', 'reflection', 'synthesis'
    title VARCHAR(200) NOT NULL,
    content TEXT NOT NULL,
    metadata JSONB NOT NULL DEFAULT '{}',
    tags JSONB NOT NULL DEFAULT '[]',
    category VARCHAR(50), -- 'dialogue', 'choice', 'reflection', 'insight', 'synthesis'
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_journal_entries_session_id ON journal_entries(session_id);
CREATE INDEX idx_journal_entries_entry_type ON journal_entries(entry_type);
CREATE INDEX idx_journal_entries_category ON journal_entries(category);
CREATE INDEX idx_journal_entries_created_at ON journal_entries(created_at DESC);
CREATE INDEX idx_journal_entries_tags ON journal_entries USING GIN(tags);
```

#### reflection_prompts

```sql
CREATE TABLE reflection_prompts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    journal_entry_id UUID REFERENCES journal_entries(id) ON DELETE CASCADE,
    session_id UUID NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
    prompt_text TEXT NOT NULL,
    player_response TEXT,
    answered BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    answered_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_reflection_prompts_session_id ON reflection_prompts(session_id);
CREATE INDEX idx_reflection_prompts_answered ON reflection_prompts(answered);
CREATE INDEX idx_reflection_prompts_journal_entry_id ON reflection_prompts(journal_entry_id);
```

#### insights

```sql
CREATE TABLE insights (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
    insight_type VARCHAR(50) NOT NULL, -- 'pattern', 'contradiction', 'growth', 'alignment'
    insight_text TEXT NOT NULL,
    supporting_data JSONB NOT NULL DEFAULT '{}',
    tags JSONB NOT NULL DEFAULT '[]',
    confidence_score FLOAT CHECK (confidence_score >= 0 AND confidence_score <= 1),
    generated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    viewed_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_insights_session_id ON insights(session_id);
CREATE INDEX idx_insights_insight_type ON insights(insight_type);
CREATE INDEX idx_insights_generated_at ON insights(generated_at DESC);
CREATE INDEX idx_insights_viewed_at ON insights(viewed_at);
CREATE INDEX idx_insights_tags ON insights USING GIN(tags);
```

#### pattern_analyses

```sql
CREATE TABLE pattern_analyses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
    pattern_type VARCHAR(50) NOT NULL, -- 'choice', 'philosophical', 'relationship', 'temporal'
    pattern_data JSONB NOT NULL DEFAULT '{}',
    visualization_data JSONB NOT NULL DEFAULT '{}',
    analyzed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(session_id, pattern_type)
);

CREATE INDEX idx_pattern_analyses_session_id ON pattern_analyses(session_id);
CREATE INDEX idx_pattern_analyses_pattern_type ON pattern_analyses(pattern_type);
```

#### synthesis_crises

```sql
CREATE TABLE synthesis_crises (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
    crisis_id VARCHAR(100) NOT NULL, -- 'conflicting_duties', etc.
    crisis_type VARCHAR(50) NOT NULL,
    crisis_state JSONB NOT NULL DEFAULT '{}',
    conflicting_philosophies JSONB NOT NULL DEFAULT '[]',
    player_resolution JSONB,
    triggered_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    resolved_at TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_synthesis_crises_session_id ON synthesis_crises(session_id);
CREATE INDEX idx_synthesis_crises_crisis_id ON synthesis_crises(crisis_id);
CREATE INDEX idx_synthesis_crises_resolved_at ON synthesis_crises(resolved_at);
```

### Enhanced Game State Structure (JSONB)

```typescript
interface GameState {
  // Phase 1-3 fields (unchanged)
  currentMentor: string | null;
  currentRegion: string | null;
  dialogueState: {...};
  choices: Array<{...}>;
  relationships: Record<string, RelationshipData>;
  philosophicalProfile: PhilosophicalProfileData;
  worldState: WorldStateData;
  timeAllocation: TimeAllocationData;
  
  // Phase 4 fields
  journalState: JournalStateData;
  insightState: InsightStateData;
  synthesisState: SynthesisStateData;
}

interface JournalStateData {
  entries: Array<JournalEntryData>;
  lastEntryDate: string;
  totalEntries: number;
  categories: Record<string, number>;
}

interface JournalEntryData {
  id: string;
  entryType: 'auto' | 'player' | 'reflection' | 'synthesis';
  title: string;
  content: string;
  metadata: {
    mentorId?: string;
    regionId?: string;
    choiceId?: string;
    dialogueSequence?: number;
  };
  tags: string[];
  category: string;
  createdAt: string;
}

interface InsightStateData {
  insights: Array<InsightData>;
  lastGenerated: string | null;
  unviewedCount: number;
}

interface InsightData {
  id: string;
  insightType: 'pattern' | 'contradiction' | 'growth' | 'alignment';
  insightText: string;
  supportingData: Record<string, any>;
  tags: string[];
  confidenceScore: number;
  generatedAt: string;
  viewedAt: string | null;
}

interface SynthesisStateData {
  activeCrises: Array<SynthesisCrisisData>;
  resolvedCrises: Array<SynthesisCrisisData>;
  synthesisScore: number; // 0-100, how well player integrates philosophies
}

interface SynthesisCrisisData {
  id: string;
  crisisId: string;
  crisisType: string;
  crisisState: Record<string, any>;
  conflictingPhilosophies: Array<{
    philosophy: string;
    mentorId: string;
    position: string;
  }>;
  playerResolution: {
    choice: string;
    reasoning: string;
    synthesisApproach: string;
  } | null;
  triggeredAt: string;
  resolvedAt: string | null;
}
```

---

## API Specifications

### Base URL

- **Development:** `http://localhost:8000`
- **Production:** `https://api.arth.game` (TBD)

### Authentication

All endpoints except `/api/auth/*` require JWT authentication via `Authorization: Bearer <token>` header.

### New API Endpoints

#### Journal Endpoints

##### GET /api/journal/{session_id}/entries

Get all journal entries for a session with optional filtering.

**Query Parameters:**
- `entry_type` (optional): Filter by type ('auto', 'player', 'reflection', 'synthesis')
- `category` (optional): Filter by category
- `tags` (optional): Comma-separated list of tags
- `limit` (optional): Number of entries to return (default: 50)
- `offset` (optional): Pagination offset (default: 0)
- `sort` (optional): Sort order ('created_at_desc', 'created_at_asc', 'updated_at_desc')

**Response (200):**
```json
{
  "entries": [
    {
      "id": "uuid",
      "session_id": "uuid",
      "entry_type": "auto",
      "title": "Meeting with Kenji",
      "content": "Today I met Kenji at the temple garden...",
      "metadata": {
        "mentor_id": "kenji",
        "region_id": "mountain_monasteries",
        "dialogue_sequence": 3
      },
      "tags": ["dialogue", "buddhism", "kenji"],
      "category": "dialogue",
      "created_at": "2025-01-10T10:00:00Z",
      "updated_at": "2025-01-10T10:00:00Z"
    }
  ],
  "total": 25,
  "limit": 50,
  "offset": 0
}
```

##### POST /api/journal/{session_id}/entries

Create a new journal entry (player-written or auto-generated).

**Request:**
```json
{
  "entry_type": "player",
  "title": "Reflections on today's journey",
  "content": "I've been thinking about what Kenji said...",
  "category": "reflection",
  "tags": ["reflection", "personal"]
}
```

**Response (200):**
```json
{
  "id": "uuid",
  "session_id": "uuid",
  "entry_type": "player",
  "title": "Reflections on today's journey",
  "content": "I've been thinking about what Kenji said...",
  "metadata": {},
  "tags": ["reflection", "personal"],
  "category": "reflection",
  "created_at": "2025-01-10T15:00:00Z",
  "updated_at": "2025-01-10T15:00:00Z"
}
```

##### GET /api/journal/{session_id}/entries/{entry_id}

Get a specific journal entry.

**Response (200):**
```json
{
  "id": "uuid",
  "session_id": "uuid",
  "entry_type": "auto",
  "title": "Meeting with Kenji",
  "content": "Today I met Kenji...",
  "metadata": {...},
  "tags": [...],
  "category": "dialogue",
  "created_at": "2025-01-10T10:00:00Z",
  "updated_at": "2025-01-10T10:00:00Z"
}
```

##### PUT /api/journal/{session_id}/entries/{entry_id}

Update a journal entry (only player-written entries can be updated).

**Request:**
```json
{
  "title": "Updated title",
  "content": "Updated content...",
  "tags": ["updated", "tags"]
}
```

**Response (200):**
```json
{
  "id": "uuid",
  "title": "Updated title",
  "content": "Updated content...",
  "updated_at": "2025-01-10T16:00:00Z"
}
```

##### DELETE /api/journal/{session_id}/entries/{entry_id}

Delete a journal entry (only player-written entries can be deleted).

**Response (200):**
```json
{
  "success": true,
  "message": "Journal entry deleted"
}
```

##### POST /api/journal/{session_id}/auto-entry

Generate an automatic journal entry based on game events.

**Request:**
```json
{
  "trigger": "dialogue_complete",
  "context": {
    "mentor_id": "kenji",
    "region_id": "mountain_monasteries",
    "dialogue_sequence": 5,
    "key_topics": ["impermanence", "attachment"]
  }
}
```

**Response (200):**
```json
{
  "id": "uuid",
  "entry_type": "auto",
  "title": "A conversation about impermanence",
  "content": "Kenji spoke of the transient nature of all things...",
  "created_at": "2025-01-10T10:30:00Z"
}
```

#### Reflection Prompt Endpoints

##### GET /api/journal/{session_id}/reflection-prompts

Get all reflection prompts for a session.

**Query Parameters:**
- `answered` (optional): Filter by answered status (true/false)

**Response (200):**
```json
{
  "prompts": [
    {
      "id": "uuid",
      "journal_entry_id": "uuid",
      "session_id": "uuid",
      "prompt_text": "How did Kenji's words about impermanence resonate with you?",
      "player_response": null,
      "answered": false,
      "created_at": "2025-01-10T10:30:00Z",
      "answered_at": null
    }
  ]
}
```

##### POST /api/journal/{session_id}/reflection-prompts

Create a new reflection prompt.

**Request:**
```json
{
  "journal_entry_id": "uuid",
  "prompt_text": "What does this choice reveal about your values?"
}
```

**Response (200):**
```json
{
  "id": "uuid",
  "journal_entry_id": "uuid",
  "prompt_text": "What does this choice reveal about your values?",
  "answered": false,
  "created_at": "2025-01-10T11:00:00Z"
}
```

##### POST /api/journal/{session_id}/reflection-prompts/{prompt_id}/answer

Answer a reflection prompt.

**Request:**
```json
{
  "player_response": "I realize that I value stability over change..."
}
```

**Response (200):**
```json
{
  "id": "uuid",
  "player_response": "I realize that I value stability over change...",
  "answered": true,
  "answered_at": "2025-01-10T11:15:00Z"
}
```

#### Insight Endpoints

##### GET /api/insights/{session_id}

Get all insights for a session.

**Query Parameters:**
- `insight_type` (optional): Filter by type ('pattern', 'contradiction', 'growth', 'alignment')
- `viewed` (optional): Filter by viewed status (true/false)
- `limit` (optional): Number of insights to return (default: 20)

**Response (200):**
```json
{
  "insights": [
    {
      "id": "uuid",
      "session_id": "uuid",
      "insight_type": "pattern",
      "insight_text": "You consistently choose actions that prioritize individual freedom over social harmony.",
      "supporting_data": {
        "choice_count": 8,
        "examples": ["choice_1", "choice_3", "choice_5"]
      },
      "tags": ["existentialism", "individualism"],
      "confidence_score": 0.87,
      "generated_at": "2025-01-10T12:00:00Z",
      "viewed_at": null
    }
  ],
  "unviewed_count": 3
}
```

##### POST /api/insights/{session_id}/generate

Generate new insights based on recent game activity.

**Request:**
```json
{
  "insight_types": ["pattern", "contradiction"],
  "context": {
    "recent_choices": 5,
    "time_range_days": 7
  }
}
```

**Response (200):**
```json
{
  "insights_generated": 2,
  "insights": [
    {
      "id": "uuid",
      "insight_type": "pattern",
      "insight_text": "...",
      "confidence_score": 0.85
    }
  ],
  "generation_time_ms": 8500
}
```

##### POST /api/insights/{session_id}/{insight_id}/view

Mark an insight as viewed.

**Response (200):**
```json
{
  "success": true,
  "viewed_at": "2025-01-10T13:00:00Z"
}
```

#### Pattern Analysis Endpoints

##### GET /api/patterns/{session_id}

Get all pattern analyses for a session.

**Response (200):**
```json
{
  "patterns": [
    {
      "id": "uuid",
      "session_id": "uuid",
      "pattern_type": "philosophical",
      "pattern_data": {
        "dominant_philosophy": "existentialism",
        "alignment_scores": {
          "existentialism": 0.75,
          "stoicism": 0.45,
          "buddhism": 0.30
        },
        "trend": "increasing_existentialism"
      },
      "visualization_data": {
        "chart_type": "line",
        "data_points": [...]
      },
      "analyzed_at": "2025-01-10T14:00:00Z",
      "updated_at": "2025-01-10T14:00:00Z"
    }
  ]
}
```

##### POST /api/patterns/{session_id}/analyze

Trigger pattern analysis for a session.

**Request:**
```json
{
  "pattern_types": ["philosophical", "choice", "temporal"]
}
```

**Response (200):**
```json
{
  "analyses_completed": 3,
  "patterns": [...],
  "analysis_time_ms": 3200
}
```

#### Reasoning Analysis Endpoints

##### POST /api/reasoning/{session_id}/analyze

Analyze free-text reasoning from a player choice.

**Request:**
```json
{
  "choice_id": "choice_123",
  "reasoning_text": "I chose this because I believe that individual freedom is more important than social harmony, even if it causes conflict.",
  "context": {
    "mentor_id": "sage",
    "region_id": "open_grasslands",
    "choice_options": ["prioritize_freedom", "prioritize_harmony"]
  }
}
```

**Response (200):**
```json
{
  "analysis": {
    "philosophical_frameworks": [
      {
        "framework": "existentialism",
        "confidence": 0.82,
        "indicators": ["individual_freedom", "authentic_choice", "meaning_creation"]
      },
      {
        "framework": "stoicism",
        "confidence": 0.35,
        "indicators": ["virtue_ethics"]
      }
    ],
    "reasoning_quality": {
      "score": 0.78,
      "strengths": ["clear_values", "consistent_logic"],
      "weaknesses": ["lacks_consideration_of_consequences"]
    },
    "alignment_with_choice": 0.85,
    "contradictions": [],
    "suggestions": "Consider how your choice affects others, not just yourself."
  }
}
```

#### Synthesis Crisis Endpoints

##### GET /api/synthesis/{session_id}/crises

Get all synthesis crises for a session.

**Query Parameters:**
- `resolved` (optional): Filter by resolved status (true/false)

**Response (200):**
```json
{
  "crises": [
    {
      "id": "uuid",
      "session_id": "uuid",
      "crisis_id": "conflicting_duties",
      "crisis_type": "duty_conflict",
      "crisis_state": {
        "situation": "A village needs help, but you promised to meet a mentor",
        "urgency": "high"
      },
      "conflicting_philosophies": [
        {
          "philosophy": "confucianism",
          "mentor_id": "lin",
          "position": "Duty to community comes first"
        },
        {
          "philosophy": "stoicism",
          "mentor_id": "marcus",
          "position": "Keep your promises, maintain integrity"
        }
      ],
      "player_resolution": null,
      "triggered_at": "2025-01-10T15:00:00Z",
      "resolved_at": null
    }
  ]
}
```

##### POST /api/synthesis/{session_id}/crises/{crisis_id}/resolve

Resolve a synthesis crisis.

**Request:**
```json
{
  "choice": "help_village",
  "reasoning": "While I made a promise, the immediate need of the village outweighs my personal commitment. I will explain to the mentor and make amends.",
  "synthesis_approach": "integrative"
}
```

**Response (200):**
```json
{
  "success": true,
  "resolution": {
    "choice": "help_village",
    "reasoning": "...",
    "synthesis_approach": "integrative",
    "synthesis_score_delta": 5
  },
  "resolved_at": "2025-01-10T15:30:00Z",
  "consequences": {
    "world_state_changes": [...],
    "relationship_changes": [...]
  }
}
```

##### POST /api/synthesis/{session_id}/check-trigger

Check if a synthesis crisis should be triggered based on current game state.

**Response (200):**
```json
{
  "should_trigger": true,
  "crisis_id": "conflicting_duties",
  "reason": "Player has engaged with conflicting philosophical traditions"
}
```

---

## Frontend Design

### Enhanced Project Structure

```
frontend/
├── src/
│   ├── core/                    # Framework-agnostic game logic
│   │   ├── gameState/
│   │   ├── dialogue/
│   │   ├── choices/
│   │   ├── relationships/
│   │   ├── profile/
│   │   ├── worldState/
│   │   ├── regions/
│   │   ├── time/
│   │   ├── journal/             # NEW
│   │   │   ├── JournalManager.ts
│   │   │   ├── AutoEntryGenerator.ts
│   │   │   └── types.ts
│   │   ├── insights/             # NEW
│   │   │   ├── InsightGenerator.ts
│   │   │   ├── PatternAnalyzer.ts
│   │   │   └── types.ts
│   │   ├── reasoning/            # NEW
│   │   │   ├── ReasoningAnalyzer.ts
│   │   │   └── types.ts
│   │   └── synthesis/            # NEW
│   │       ├── SynthesisEngine.ts
│   │       ├── CrisisDetector.ts
│   │       └── types.ts
│   ├── services/
│   │   ├── api/
│   │   │   ├── client.ts
│   │   │   ├── auth.ts
│   │   │   ├── sessions.ts
│   │   │   ├── dialogue.ts
│   │   │   ├── relationships.ts
│   │   │   ├── profile.ts
│   │   │   ├── mentors.ts
│   │   │   ├── regions.ts
│   │   │   ├── worldState.ts
│   │   │   ├── time.ts
│   │   │   ├── journal.ts        # NEW
│   │   │   ├── insights.ts       # NEW
│   │   │   ├── reasoning.ts      # NEW
│   │   │   └── synthesis.ts     # NEW
│   │   └── storage/
│   ├── ui/
│   │   ├── components/
│   │   │   ├── common/
│   │   │   ├── dialogue/
│   │   │   ├── choices/
│   │   │   ├── relationships/
│   │   │   ├── profile/
│   │   │   ├── mentors/
│   │   │   ├── regions/
│   │   │   ├── worldState/
│   │   │   ├── time/
│   │   │   ├── journal/          # NEW
│   │   │   │   ├── JournalView.tsx
│   │   │   │   ├── JournalEntry.tsx
│   │   │   │   ├── JournalEditor.tsx
│   │   │   │   ├── EntryList.tsx
│   │   │   │   ├── EntryFilter.tsx
│   │   │   │   └── EntrySearch.tsx
│   │   │   ├── insights/         # NEW
│   │   │   │   ├── InsightsView.tsx
│   │   │   │   ├── InsightCard.tsx
│   │   │   │   ├── PatternVisualization.tsx
│   │   │   │   └── InsightBadge.tsx
│   │   │   ├── reflection/       # NEW
│   │   │   │   ├── ReflectionPrompt.tsx
│   │   │   │   ├── ReflectionResponse.tsx
│   │   │   │   └── PromptList.tsx
│   │   │   ├── reasoning/        # NEW
│   │   │   │   ├── ReasoningInput.tsx
│   │   │   │   ├── ReasoningAnalysis.tsx
│   │   │   │   └── FrameworkIndicator.tsx
│   │   │   └── synthesis/        # NEW
│   │   │       ├── SynthesisCrisisView.tsx
│   │   │       ├── ConflictDisplay.tsx
│   │   │       ├── ResolutionInput.tsx
│   │   │       └── SynthesisScore.tsx
│   │   ├── screens/
│   │   │   ├── LoginScreen.tsx
│   │   │   ├── MainMenuScreen.tsx
│   │   │   ├── GameScreen.tsx
│   │   │   ├── MentorSelectionScreen.tsx
│   │   │   ├── RelationshipScreen.tsx
│   │   │   ├── ProfileScreen.tsx
│   │   │   ├── RegionSelectionScreen.tsx
│   │   │   ├── TimeManagementScreen.tsx
│   │   │   ├── WorldStateScreen.tsx
│   │   │   ├── JournalScreen.tsx          # NEW
│   │   │   ├── InsightsScreen.tsx         # NEW
│   │   │   └── SynthesisScreen.tsx        # NEW
│   │   └── hooks/
│   │       ├── useAuth.ts
│   │       ├── useGameSession.ts
│   │       ├── useDialogue.ts
│   │       ├── useRelationships.ts
│   │       ├── useProfile.ts
│   │       ├── useMentors.ts
│   │       ├── useRegions.ts
│   │       ├── useWorldState.ts
│   │       ├── useTime.ts
│   │       ├── useJournal.ts              # NEW
│   │       ├── useInsights.ts             # NEW
│   │       ├── useReasoning.ts            # NEW
│   │       └── useSynthesis.ts            # NEW
│   ├── store/
│   │   ├── authStore.ts
│   │   ├── gameStore.ts
│   │   ├── dialogueStore.ts
│   │   ├── relationshipStore.ts
│   │   ├── profileStore.ts
│   │   ├── regionStore.ts
│   │   ├── worldStateStore.ts
│   │   ├── timeStore.ts
│   │   ├── journalStore.ts                # NEW
│   │   ├── insightsStore.ts               # NEW
│   │   └── synthesisStore.ts             # NEW
│   └── types/
│       ├── api.ts
│       ├── game.ts
│       ├── dialogue.ts
│       ├── relationships.ts
│       ├── profile.ts
│       ├── regions.ts
│       ├── worldState.ts
│       ├── time.ts
│       ├── journal.ts                     # NEW
│       ├── insights.ts                   # NEW
│       ├── reasoning.ts                  # NEW
│       └── synthesis.ts                  # NEW
```

### New Core Logic Classes

#### JournalManager Class

```typescript
// src/core/journal/JournalManager.ts

import { JournalEntryData, JournalStateData } from './types';

export class JournalManager {
  private journalState: JournalStateData;

  constructor(initialState?: JournalStateData) {
    this.journalState = initialState || this.createDefault();
  }

  getJournalState(): JournalStateData {
    return { ...this.journalState };
  }

  addEntry(entry: JournalEntryData): void {
    this.journalState.entries.push(entry);
    this.journalState.totalEntries++;
    this.journalState.lastEntryDate = entry.createdAt;
    
    // Update category count
    if (!this.journalState.categories[entry.category]) {
      this.journalState.categories[entry.category] = 0;
    }
    this.journalState.categories[entry.category]++;
  }

  getEntries(filters?: {
    entryType?: string;
    category?: string;
    tags?: string[];
  }): JournalEntryData[] {
    let entries = [...this.journalState.entries];
    
    if (filters?.entryType) {
      entries = entries.filter(e => e.entryType === filters.entryType);
    }
    if (filters?.category) {
      entries = entries.filter(e => e.category === filters.category);
    }
    if (filters?.tags && filters.tags.length > 0) {
      entries = entries.filter(e => 
        filters.tags!.some(tag => e.tags.includes(tag))
      );
    }
    
    return entries.sort((a, b) => 
      new Date(b.createdAt).getTime() - new Date(a.createdAt).getTime()
    );
  }

  searchEntries(query: string): JournalEntryData[] {
    const lowerQuery = query.toLowerCase();
    return this.journalState.entries.filter(entry =>
      entry.title.toLowerCase().includes(lowerQuery) ||
      entry.content.toLowerCase().includes(lowerQuery) ||
      entry.tags.some(tag => tag.toLowerCase().includes(lowerQuery))
    );
  }

  private createDefault(): JournalStateData {
    return {
      entries: [],
      lastEntryDate: new Date().toISOString(),
      totalEntries: 0,
      categories: {},
    };
  }
}
```

#### InsightGenerator Class

```typescript
// src/core/insights/InsightGenerator.ts

import { InsightData, PatternData } from './types';

export class InsightGenerator {
  generatePatternInsight(
    choices: Array<{ choice: string; reasoning: string }>,
    philosophicalProfile: any
  ): InsightData | null {
    // Analyze choices for patterns
    const patterns = this.detectPatterns(choices);
    
    if (patterns.length === 0) return null;
    
    const dominantPattern = patterns[0];
    
    return {
      id: `insight_${Date.now()}`,
      insightType: 'pattern',
      insightText: this.formatPatternInsight(dominantPattern),
      supportingData: {
        pattern: dominantPattern,
        choiceCount: choices.length,
        examples: choices.slice(0, 3).map(c => c.choice)
      },
      tags: dominantPattern.tags,
      confidenceScore: dominantPattern.confidence,
      generatedAt: new Date().toISOString(),
      viewedAt: null,
    };
  }

  generateContradictionInsight(
    choices: Array<{ choice: string; reasoning: string; timestamp: string }>
  ): InsightData | null {
    const contradictions = this.findContradictions(choices);
    
    if (contradictions.length === 0) return null;
    
    const contradiction = contradictions[0];
    
    return {
      id: `insight_${Date.now()}`,
      insightType: 'contradiction',
      insightText: this.formatContradictionInsight(contradiction),
      supportingData: {
        contradiction: contradiction,
        examples: contradiction.examples
      },
      tags: ['contradiction', 'self-awareness'],
      confidenceScore: contradiction.confidence,
      generatedAt: new Date().toISOString(),
      viewedAt: null,
    };
  }

  private detectPatterns(choices: any[]): PatternData[] {
    // Pattern detection logic
    // Returns array of detected patterns with confidence scores
    return [];
  }

  private findContradictions(choices: any[]): any[] {
    // Contradiction detection logic
    return [];
  }

  private formatPatternInsight(pattern: PatternData): string {
    return `You consistently ${pattern.description}.`;
  }

  private formatContradictionInsight(contradiction: any): string {
    return `You said "${contradiction.statement1}" but later chose "${contradiction.statement2}".`;
  }
}
```

#### SynthesisEngine Class

```typescript
// src/core/synthesis/SynthesisEngine.ts

import { SynthesisCrisisData, SynthesisStateData } from './types';

export class SynthesisEngine {
  private synthesisState: SynthesisStateData;

  constructor(initialState?: SynthesisStateData) {
    this.synthesisState = initialState || this.createDefault();
  }

  checkCrisisTrigger(
    relationships: Record<string, any>,
    philosophicalProfile: any,
    recentChoices: any[]
  ): SynthesisCrisisData | null {
    // Check if conditions are met for a synthesis crisis
    const conflictingPhilosophies = this.detectConflicts(
      relationships,
      philosophicalProfile
    );
    
    if (conflictingPhilosophies.length < 2) return null;
    
    return {
      id: `crisis_${Date.now()}`,
      crisisId: 'conflicting_duties',
      crisisType: 'duty_conflict',
      crisisState: {
        situation: this.generateCrisisSituation(conflictingPhilosophies),
        urgency: 'high'
      },
      conflictingPhilosophies: conflictingPhilosophies,
      playerResolution: null,
      triggeredAt: new Date().toISOString(),
      resolvedAt: null,
    };
  }

  resolveCrisis(
    crisis: SynthesisCrisisData,
    resolution: {
      choice: string;
      reasoning: string;
      synthesisApproach: string;
    }
  ): number {
    // Calculate synthesis score delta based on resolution quality
    const score = this.calculateSynthesisScore(crisis, resolution);
    this.synthesisState.synthesisScore += score;
    
    return score;
  }

  private detectConflicts(relationships: any, profile: any): any[] {
    // Detect conflicting philosophical positions
    return [];
  }

  private generateCrisisSituation(philosophies: any[]): string {
    // Generate crisis situation narrative
    return "A situation arises that forces you to choose between conflicting values...";
  }

  private calculateSynthesisScore(crisis: any, resolution: any): number {
    // Calculate how well the resolution integrates conflicting philosophies
    return 5; // Example score
  }

  private createDefault(): SynthesisStateData {
    return {
      activeCrises: [],
      resolvedCrises: [],
      synthesisScore: 0,
    };
  }
}
```

### New UI Components

#### JournalView Component

```typescript
// src/ui/components/journal/JournalView.tsx

import { useJournal } from '@/ui/hooks/useJournal';
import { EntryList } from './EntryList';
import { EntryFilter } from './EntryFilter';
import { EntrySearch } from './EntrySearch';

export function JournalView() {
  const { entries, filters, setFilters, searchQuery, setSearchQuery } = useJournal();

  return (
    <div className="journal-view">
      <div className="journal-header">
        <h2>Journal</h2>
        <EntrySearch value={searchQuery} onChange={setSearchQuery} />
      </div>
      <EntryFilter filters={filters} onFiltersChange={setFilters} />
      <EntryList entries={entries} />
    </div>
  );
}
```

#### InsightsView Component

```typescript
// src/ui/components/insights/InsightsView.tsx

import { useInsights } from '@/ui/hooks/useInsights';
import { InsightCard } from './InsightCard';
import { PatternVisualization } from './PatternVisualization';

export function InsightsView() {
  const { insights, patterns, unviewedCount } = useInsights();

  return (
    <div className="insights-view">
      <div className="insights-header">
        <h2>Insights</h2>
        {unviewedCount > 0 && (
          <span className="unviewed-badge">{unviewedCount} new</span>
        )}
      </div>
      <div className="insights-content">
        <div className="insights-list">
          {insights.map(insight => (
            <InsightCard key={insight.id} insight={insight} />
          ))}
        </div>
        <div className="patterns-section">
          <h3>Patterns</h3>
          <PatternVisualization patterns={patterns} />
        </div>
      </div>
    </div>
  );
}
```

#### SynthesisCrisisView Component

```typescript
// src/ui/components/synthesis/SynthesisCrisisView.tsx

import { useSynthesis } from '@/ui/hooks/useSynthesis';
import { ConflictDisplay } from './ConflictDisplay';
import { ResolutionInput } from './ResolutionInput';

export function SynthesisCrisisView() {
  const { activeCrisis, resolveCrisis } = useSynthesis();

  if (!activeCrisis) return null;

  return (
    <div className="synthesis-crisis-view">
      <div className="crisis-header">
        <h2>A Moment of Conflict</h2>
        <p className="crisis-situation">{activeCrisis.crisisState.situation}</p>
      </div>
      <ConflictDisplay conflicts={activeCrisis.conflictingPhilosophies} />
      <ResolutionInput 
        crisis={activeCrisis}
        onResolve={resolveCrisis}
      />
    </div>
  );
}
```

---

## Backend Design

### Enhanced Project Structure

```
backend/
├── app/
│   ├── api/
│   │   └── v1/
│   │       ├── auth.py
│   │       ├── sessions.py
│   │       ├── dialogue.py
│   │       ├── relationships.py
│   │       ├── profile.py
│   │       ├── mentors.py
│   │       ├── regions.py
│   │       ├── world_state.py
│   │       ├── time.py
│   │       ├── journal.py          # NEW
│   │       ├── insights.py          # NEW
│   │       ├── reasoning.py        # NEW
│   │       └── synthesis.py        # NEW
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── session_service.py
│   │   ├── dialogue_service.py
│   │   ├── llm_service.py
│   │   ├── relationship_service.py
│   │   ├── profile_service.py
│   │   ├── region_service.py
│   │   ├── world_state_service.py
│   │   ├── time_service.py
│   │   ├── consequence_service.py
│   │   ├── journal_service.py      # NEW
│   │   ├── insight_service.py      # NEW
│   │   ├── pattern_analysis_service.py  # NEW
│   │   ├── reasoning_service.py    # NEW
│   │   └── synthesis_service.py    # NEW
│   ├── models/
│   │   ├── user.py
│   │   ├── session.py
│   │   ├── dialogue.py
│   │   ├── relationship.py
│   │   ├── profile.py
│   │   ├── choice.py
│   │   ├── region.py
│   │   ├── world_state.py
│   │   ├── time.py
│   │   ├── journal.py              # NEW
│   │   ├── insight.py              # NEW
│   │   ├── pattern_analysis.py     # NEW
│   │   └── synthesis.py           # NEW
│   └── database/
│       └── repositories/
│           ├── user_repo.py
│           ├── session_repo.py
│           ├── dialogue_repo.py
│           ├── relationship_repo.py
│           ├── profile_repo.py
│           ├── choice_repo.py
│           ├── region_repo.py
│           ├── world_state_repo.py
│           ├── time_repo.py
│           ├── journal_repo.py     # NEW
│           ├── insight_repo.py     # NEW
│           ├── pattern_analysis_repo.py  # NEW
│           └── synthesis_repo.py   # NEW
├── data/
│   ├── mentors/
│   ├── regions/
│   ├── journal_templates/          # NEW
│   ├── reflection_prompts/        # NEW
│   └── synthesis_crises/           # NEW
```

### New Service: JournalService

```python
# app/services/journal_service.py

from typing import Optional, List, Dict
from app.database.repositories.journal_repo import JournalRepository
from app.models.journal import JournalEntry, ReflectionPrompt
from app.services.llm_service import LLMService

class JournalService:
    def __init__(
        self,
        journal_repo: JournalRepository,
        llm_service: LLMService
    ):
        self.journal_repo = journal_repo
        self.llm_service = llm_service
    
    async def create_entry(
        self,
        session_id: str,
        entry_type: str,
        title: str,
        content: str,
        category: str,
        tags: List[str],
        metadata: Dict
    ) -> JournalEntry:
        return await self.journal_repo.create(
            session_id=session_id,
            entry_type=entry_type,
            title=title,
            content=content,
            category=category,
            tags=tags,
            metadata=metadata
        )
    
    async def generate_auto_entry(
        self,
        session_id: str,
        trigger: str,
        context: Dict
    ) -> JournalEntry:
        # Use LLM to generate journal entry
        entry_content = await self.llm_service.generate_journal_entry(
            trigger=trigger,
            context=context
        )
        
        return await self.create_entry(
            session_id=session_id,
            entry_type='auto',
            title=entry_content['title'],
            content=entry_content['content'],
            category=context.get('category', 'dialogue'),
            tags=entry_content.get('tags', []),
            metadata=context
        )
    
    async def get_entries(
        self,
        session_id: str,
        filters: Optional[Dict] = None
    ) -> List[JournalEntry]:
        return await self.journal_repo.get_by_session(
            session_id,
            filters=filters
        )
```

### New Service: InsightService

```python
# app/services/insight_service.py

from typing import List, Optional
from app.database.repositories.insight_repo import InsightRepository
from app.database.repositories.choice_repo import ChoiceRepository
from app.services.llm_service import LLMService
from app.models.insight import Insight

class InsightService:
    def __init__(
        self,
        insight_repo: InsightRepository,
        choice_repo: ChoiceRepository,
        llm_service: LLMService
    ):
        self.insight_repo = insight_repo
        self.choice_repo = choice_repo
        self.llm_service = llm_service
    
    async def generate_insights(
        self,
        session_id: str,
        insight_types: List[str]
    ) -> List[Insight]:
        # Get recent choices and game state
        choices = await self.choice_repo.get_recent_by_session(session_id, limit=20)
        
        insights = []
        for insight_type in insight_types:
            insight = await self._generate_insight(
                session_id,
                insight_type,
                choices
            )
            if insight:
                insights.append(insight)
        
        return insights
    
    async def _generate_insight(
        self,
        session_id: str,
        insight_type: str,
        choices: List
    ) -> Optional[Insight]:
        # Use LLM to analyze patterns and generate insight
        analysis = await self.llm_service.analyze_for_insights(
            insight_type=insight_type,
            choices=choices
        )
        
        if not analysis or analysis['confidence'] < 0.6:
            return None
        
        return await self.insight_repo.create(
            session_id=session_id,
            insight_type=insight_type,
            insight_text=analysis['text'],
            supporting_data=analysis['supporting_data'],
            tags=analysis.get('tags', []),
            confidence_score=analysis['confidence']
        )
```

### New Service: SynthesisService

```python
# app/services/synthesis_service.py

from typing import Optional, List
from app.database.repositories.synthesis_repo import SynthesisRepository
from app.database.repositories.relationship_repo import RelationshipRepository
from app.models.synthesis import SynthesisCrisis
from app.services.llm_service import LLMService

class SynthesisService:
    def __init__(
        self,
        synthesis_repo: SynthesisRepository,
        relationship_repo: RelationshipRepository,
        llm_service: LLMService
    ):
        self.synthesis_repo = synthesis_repo
        self.relationship_repo = relationship_repo
        self.llm_service = llm_service
    
    async def check_crisis_trigger(
        self,
        session_id: str
    ) -> Optional[SynthesisCrisis]:
        # Check if conditions are met for synthesis crisis
        relationships = await self.relationship_repo.get_by_session(session_id)
        
        # Use LLM to detect conflicts
        conflicts = await self.llm_service.detect_philosophical_conflicts(
            relationships=relationships
        )
        
        if len(conflicts) < 2:
            return None
        
        # Generate crisis
        crisis_data = await self.llm_service.generate_synthesis_crisis(
            conflicts=conflicts
        )
        
        return await self.synthesis_repo.create(
            session_id=session_id,
            crisis_id=crisis_data['crisis_id'],
            crisis_type=crisis_data['crisis_type'],
            crisis_state=crisis_data['crisis_state'],
            conflicting_philosophies=conflicts
        )
    
    async def resolve_crisis(
        self,
        crisis_id: str,
        choice: str,
        reasoning: str,
        synthesis_approach: str
    ) -> SynthesisCrisis:
        crisis = await self.synthesis_repo.get_by_id(crisis_id)
        
        # Calculate synthesis score
        score = await self.llm_service.evaluate_synthesis_quality(
            crisis=crisis,
            resolution={'choice': choice, 'reasoning': reasoning}
        )
        
        return await self.synthesis_repo.update(
            crisis_id,
            {
                'player_resolution': {
                    'choice': choice,
                    'reasoning': reasoning,
                    'synthesis_approach': synthesis_approach
                },
                'resolved_at': datetime.utcnow()
            }
        )
```

---

## LLM Integration Design

### Enhanced LLM Service Methods

#### Journal Entry Generation

```python
async def generate_journal_entry(
    self,
    trigger: str,
    context: Dict
) -> Dict:
    prompt = f"""
    Generate a reflective journal entry based on the following game event:
    
    Trigger: {trigger}
    Context: {json.dumps(context, indent=2)}
    
    The entry should:
    - Be written in first person from the player's perspective
    - Reflect on the philosophical significance of the event
    - Be thoughtful and introspective
    - Be 2-4 paragraphs long
    - Include a meaningful title
    
    Return JSON with: title, content, tags
    """
    
    response = await self.openai_client.chat.completions.create(
        model="gpt-4",
        messages=[{"role": "system", "content": prompt}],
        response_format={"type": "json_object"}
    )
    
    return json.loads(response.choices[0].message.content)
```

#### Insight Generation

```python
async def analyze_for_insights(
    self,
    insight_type: str,
    choices: List
) -> Dict:
    prompt = f"""
    Analyze the following player choices for {insight_type} insights:
    
    Choices: {json.dumps(choices, indent=2)}
    
    Identify:
    - Patterns in decision-making
    - Philosophical alignments
    - Contradictions or inconsistencies
    - Growth or change over time
    
    Return JSON with: text, supporting_data, tags, confidence (0-1)
    """
    
    # Implementation...
```

#### Reasoning Analysis

```python
async def analyze_reasoning(
    self,
    reasoning_text: str,
    context: Dict
) -> Dict:
    prompt = f"""
    Analyze the following player reasoning for philosophical frameworks:
    
    Reasoning: {reasoning_text}
    Context: {json.dumps(context, indent=2)}
    
    Identify:
    - Philosophical frameworks present (existentialism, stoicism, etc.)
    - Confidence scores for each framework
    - Reasoning quality (clarity, consistency, depth)
    - Alignment with the actual choice made
    - Contradictions or gaps
    
    Return JSON with: philosophical_frameworks, reasoning_quality, alignment, contradictions, suggestions
    """
    
    # Implementation...
```

#### Synthesis Crisis Generation

```python
async def generate_synthesis_crisis(
    self,
    conflicts: List
) -> Dict:
    prompt = f"""
    Generate a synthesis crisis scenario based on these conflicting philosophies:
    
    Conflicts: {json.dumps(conflicts, indent=2)}
    
    Create:
    - A compelling situation that forces a choice
    - Clear positions from each conflicting philosophy
    - Multiple valid resolution paths
    - A crisis_id and crisis_type
    
    Return JSON with: crisis_id, crisis_type, crisis_state
    """
    
    # Implementation...
```

---

## Data Models & Types

### TypeScript Types

```typescript
// src/types/journal.ts

export interface JournalEntry {
  id: string;
  session_id: string;
  entry_type: 'auto' | 'player' | 'reflection' | 'synthesis';
  title: string;
  content: string;
  metadata: Record<string, any>;
  tags: string[];
  category: string;
  created_at: string;
  updated_at: string;
}

export interface ReflectionPrompt {
  id: string;
  journal_entry_id: string | null;
  session_id: string;
  prompt_text: string;
  player_response: string | null;
  answered: boolean;
  created_at: string;
  answered_at: string | null;
}

// src/types/insights.ts

export interface Insight {
  id: string;
  session_id: string;
  insight_type: 'pattern' | 'contradiction' | 'growth' | 'alignment';
  insight_text: string;
  supporting_data: Record<string, any>;
  tags: string[];
  confidence_score: number;
  generated_at: string;
  viewed_at: string | null;
}

export interface PatternAnalysis {
  id: string;
  session_id: string;
  pattern_type: 'choice' | 'philosophical' | 'relationship' | 'temporal';
  pattern_data: Record<string, any>;
  visualization_data: Record<string, any>;
  analyzed_at: string;
  updated_at: string;
}

// src/types/synthesis.ts

export interface SynthesisCrisis {
  id: string;
  session_id: string;
  crisis_id: string;
  crisis_type: string;
  crisis_state: Record<string, any>;
  conflicting_philosophies: Array<{
    philosophy: string;
    mentor_id: string;
    position: string;
  }>;
  player_resolution: {
    choice: string;
    reasoning: string;
    synthesis_approach: string;
  } | null;
  triggered_at: string;
  resolved_at: string | null;
}
```

### Python Models

```python
# app/models/journal.py

class JournalEntry(Base):
    __tablename__ = "journal_entries"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id"), nullable=False)
    entry_type = Column(String(50), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    metadata = Column(JSON, nullable=False, default=dict)
    tags = Column(JSON, nullable=False, default=list)
    category = Column(String(50))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

# app/models/insight.py

class Insight(Base):
    __tablename__ = "insights"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id"), nullable=False)
    insight_type = Column(String(50), nullable=False)
    insight_text = Column(Text, nullable=False)
    supporting_data = Column(JSON, nullable=False, default=dict)
    tags = Column(JSON, nullable=False, default=list)
    confidence_score = Column(Float, CheckConstraint('confidence_score >= 0 AND confidence_score <= 1'))
    generated_at = Column(DateTime(timezone=True), server_default=func.now())
    viewed_at = Column(DateTime(timezone=True))

# app/models/synthesis.py

class SynthesisCrisis(Base):
    __tablename__ = "synthesis_crises"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id"), nullable=False)
    crisis_id = Column(String(100), nullable=False)
    crisis_type = Column(String(50), nullable=False)
    crisis_state = Column(JSON, nullable=False, default=dict)
    conflicting_philosophies = Column(JSON, nullable=False, default=list)
    player_resolution = Column(JSON)
    triggered_at = Column(DateTime(timezone=True), server_default=func.now())
    resolved_at = Column(DateTime(timezone=True))
```

---

## UI/UX Specifications

### Design Principles

1. **Reflective Space:** Journal and insights should feel like a quiet, contemplative space
2. **Non-Judgmental:** Insights present observations, not evaluations
3. **Discoverable:** Patterns and insights should feel like discoveries, not impositions
4. **Integrative:** Synthesis crises should feel like natural conflicts, not forced choices
5. **Personal:** All content should feel personal and relevant to the player's journey

### New UI Components

**Journal View:**
- Clean, readable typography
- Filterable and searchable entry list
- Rich text editor for player entries
- Visual distinction between auto and player entries
- Tag-based organization

**Insights View:**
- Card-based layout for insights
- Confidence indicators
- Pattern visualizations (charts, graphs)
- Unviewed badge for new insights
- Expandable detail views

**Synthesis Crisis View:**
- Dramatic but not overwhelming presentation
- Clear conflict visualization
- Space for thoughtful resolution input
- Multiple valid paths clearly presented

### Color Palette Enhancements

- **Journal:** Warm, paper-like tones (#F5F1E8, #E8E0D3)
- **Insights:** Thoughtful blues and purples (#6B7A8F, #8B9DC3, #A8B5D1)
- **Synthesis:** Tension colors - deep oranges and reds (#C19A6B, #B8860B)

---

## Content Specifications

### Journal Entry Templates

**Auto-Entry Triggers:**
- After completing a dialogue sequence
- After making a significant choice
- After visiting a new region
- After a synthesis crisis resolution
- After receiving an insight

**Template Examples:**

```json
{
  "trigger": "dialogue_complete",
  "template": "Today I spoke with {mentor_name} about {topic}. {reflection_prompt}",
  "reflection_prompt": "Their words made me think about..."
}
```

### Reflection Prompts Library

**After Choices:**
- "What does this choice reveal about what you value most?"
- "How does this align with what you've learned from your mentors?"
- "What would you do differently if you could?"

**After Mentor Teachings:**
- "How does {mentor_name}'s perspective challenge your own?"
- "What resonates with you from this conversation?"
- "What questions remain unanswered?"

**After Synthesis Moments:**
- "How did you navigate the conflict between these philosophies?"
- "What did you learn about yourself in this moment?"
- "How will this experience shape your future choices?"

### First Synthesis Crisis: "Conflicting Duties"

**Setup:**
A village needs immediate help (flood, bandits, etc.), but the player has made a promise to meet a mentor at a specific time. Both Lin (Confucianism - duty to community) and Marcus (Stoicism - keep promises) offer conflicting advice.

**Resolution Paths:**
1. **Help Village First:** Prioritize immediate need, explain to mentor later
2. **Keep Promise:** Honor commitment, find alternative help for village
3. **Synthesis:** Organize others to help village while keeping promise
4. **Question the Premise:** Challenge whether the conflict is real

**Outcomes:**
All paths are valid. The quality of reasoning and synthesis approach determines synthesis score.

---

## Error Handling

### Enhanced Error Handling

Error handling follows Phase 3 patterns with additional considerations:

**Journal Errors:**
- `400`: Invalid entry type or category
- `400`: Entry too long (max 10,000 characters)
- `404`: Journal entry not found
- `403`: Cannot modify auto-generated entries

**Insight Errors:**
- `400`: Invalid insight type
- `429`: Too many insight generation requests (rate limit)
- `500`: LLM service unavailable for insight generation

**Synthesis Errors:**
- `400`: Invalid crisis resolution format
- `404`: Synthesis crisis not found
- `400`: Crisis already resolved

All errors follow the standard format:
```json
{
  "detail": "Error message",
  "code": "ERROR_CODE"
}
```

---

## Security Design

### Security Considerations

Security follows Phase 3 patterns with no significant changes:

- **Authentication:** JWT tokens required for all endpoints
- **Authorization:** Users can only access their own sessions, journals, and insights
- **Input Validation:** All journal entries, reasoning text, and synthesis resolutions validated
- **SQL Injection:** SQLAlchemy ORM prevents injection
- **Rate Limiting:** 
  - Journal entries: 50 per hour
  - Insight generation: 10 per hour
  - Reasoning analysis: 20 per hour
- **Content Filtering:** Journal entries and reasoning text checked for inappropriate content

**New Validation Rules:**
- Journal entry content max length: 10,000 characters
- Reasoning text max length: 2,000 characters
- Synthesis resolution max length: 1,000 characters
- Tags must be alphanumeric with underscores/hyphens only

---

## Testing Specifications

### Unit Tests

**Frontend:**
- JournalManager class methods
- InsightGenerator class methods
- PatternAnalyzer class methods
- SynthesisEngine class methods
- Journal entry filtering and search
- Pattern detection algorithms

**Backend:**
- JournalService methods
- InsightService methods
- PatternAnalysisService methods
- ReasoningService methods
- SynthesisService methods
- LLM prompt generation

### Integration Tests

- Journal entry creation and retrieval flow
- Auto-entry generation flow
- Insight generation flow
- Pattern analysis flow
- Reasoning analysis flow
- Synthesis crisis trigger and resolution flow
- Reflection prompt creation and response flow

### E2E Tests

- Player writes journal entry
- Auto-entry generated after dialogue
- Insights generated and displayed
- Pattern visualization updates
- Synthesis crisis triggered and resolved
- Reflection prompts answered

### Test Coverage Goals

- **Unit Tests:** 75% coverage
- **Integration Tests:** All critical paths covered
- **E2E Tests:** Main user flows

---

## Deployment Specifications

### Database Migrations

**New Migration: 005_add_journal_insights_synthesis.py**

```python
def upgrade():
    op.create_table('journal_entries', ...)
    op.create_table('reflection_prompts', ...)
    op.create_table('insights', ...)
    op.create_table('pattern_analyses', ...)
    op.create_table('synthesis_crises', ...)
    op.create_index(...)
```

### Environment Variables

No new environment variables required. Uses same configuration as Phase 3.

### Deployment Steps

1. Run database migrations
2. Deploy backend with new services
3. Deploy frontend with new components
4. Verify journal templates and reflection prompts are included
5. Test journal entry creation and retrieval
6. Test insight generation
7. Test synthesis crisis system
8. Verify LLM integration for all new features

### Rollback Plan

- Database migrations are reversible
- Backend can rollback to Phase 3 endpoints
- Frontend can hide new features with feature flags

---

## Conclusion

This design specification provides the detailed technical blueprint for Phase 4 implementation. All components, APIs, data models, and integration points are specified to enable development to begin immediately.

**Key Additions from Phase 3:**
1. Journal system with auto-generated and player-written entries
2. AI-generated insights (patterns, contradictions, growth, alignment)
3. Free-text reasoning analysis with philosophical framework detection
4. Reflection prompt system for deeper engagement
5. First synthesis crisis: "Conflicting Duties"
6. Pattern visualization and analysis
7. Enhanced LLM integration for journal, insights, and synthesis

**Next Steps:**
1. Review and approve this specification
2. Create database migrations for new tables
3. Implement backend services (JournalService, InsightService, SynthesisService)
4. Build frontend components (JournalView, InsightsView, SynthesisCrisisView)
5. Create journal templates and reflection prompts
6. Implement first synthesis crisis content
7. Begin Week 1-2 implementation tasks

---

**Document Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Ready for Implementation

