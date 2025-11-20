# ARTH Phase 3 - Detailed Design Specification

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Design Phase  
**Phase:** 3 - Regions, World State & Consequences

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

### Phase 3 Goals

Phase 3 expands the gameplay by introducing spatial context, world state management, and meaningful consequences:

1. **Regions** - Players can navigate between 2-3 distinct regions (Mountain Monasteries, Coastal Trade Cities, Open Grasslands)
2. **World State System** - Track changes in the world based on player choices
3. **Time Management** - Limited attention/day allocation creates meaningful trade-offs
4. **Consequence System** - Choices create visible, persistent changes in regions
5. **Region Navigation** - UI for traveling between regions and exploring locations
6. **State Persistence** - World state persists across sessions, showing changes over time
7. **Visual Feedback** - Regions change visually based on player actions

### Success Criteria

- ✅ Player can navigate between 2-3 regions
- ✅ Each region has distinct visual identity and culture
- ✅ Choices create visible changes in the world
- ✅ Time management system works and creates meaningful trade-offs
- ✅ Returning to locations shows changes from previous visits
- ✅ World state persists across sessions
- ✅ ~3-5 hours of playable content
- ✅ Zero critical bugs
- ✅ API response time < 300ms (non-LLM)
- ✅ World state update time < 1s
- ✅ LLM response time < 8s

### Scope Boundaries

**In Scope:**
- 2-3 regions with distinct identities (Mountain Monasteries, Coastal Trade Cities, Open Grasslands)
- World state tracking and persistence
- Region state management
- Time/attention allocation system (3-5 points per day)
- Consequence calculation and propagation
- Visual change indicators for regions
- Region navigation UI
- State history tracking (for showing changes over time)
- Activity cost system (dialogue, exploration, etc.)
- Immediate, short-term, and long-term consequences

**Out of Scope (Future Phases):**
- Journal system (Phase 4)
- Free-text reasoning analysis (Phase 4)
- Synthesis crises (Phase 4)
- Legacy system (Phase 5)
- Creation system (Phase 5)
- NPC-to-NPC interactions (Phase 5)
- More than 3 regions (Phase 5+)

---

## System Architecture

### Phase 3 Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        A[React Frontend<br/>TypeScript]
        A1[UI Components]
        A2[Game Logic Core]
        A3[Zustand Store]
        A4[WorldStateManager]
        A5[RegionManager]
        A6[TimeManager]
        A7[ConsequenceCalculator]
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
        B --> B1
        B --> B2
        B --> B3
        B --> B4
        B --> B5
        B --> B6
        B --> B7
        B --> B8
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
        C10[Consequence Service]
    end
    
    subgraph "Data Layer"
        D1[(PostgreSQL<br/>Game State)]
        D2[(Redis<br/>Cache)]
    end
    
    subgraph "External"
        E1[OpenAI API]
    end
    
    A -->|HTTP| B
    B1 --> C1
    B2 --> C2
    B3 --> C3
    B4 --> C5
    B5 --> C6
    B6 --> C7
    B7 --> C8
    B8 --> C9
    C3 --> C4
    C3 --> C10
    C7 --> C8
    C8 --> C10
    C9 --> C10
    C1 --> D1
    C2 --> D1
    C3 --> D1
    C5 --> D1
    C6 --> D1
    C7 --> D1
    C8 --> D1
    C9 --> D1
    C4 --> E1
    C4 --> D2
```

### Technology Stack

**Frontend:**
- React 18.2+ (unchanged from Phase 2)
- TypeScript 5.0+ (unchanged)
- Vite 5.0+ (unchanged)
- React Router 6.0+ (unchanged)
- Zustand 4.0+ (unchanged)
- Axios 1.0+ (unchanged)
- CSS Modules / Tailwind CSS (unchanged)
- **New:** Map/region visualization library (e.g., Leaflet, D3.js, or custom SVG)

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
- World state tracking system
- Region management system
- Time/attention allocation system
- Consequence calculation engine
- State history tracking
- Visual change tracking

---

## Database Design

### Phase 3 Schema

```mermaid
erDiagram
    USER ||--o{ GAME_SESSION : has
    GAME_SESSION ||--o{ DIALOGUE_LOG : contains
    GAME_SESSION ||--o{ RELATIONSHIP : has
    GAME_SESSION ||--o{ PHILOSOPHICAL_PROFILE : has
    GAME_SESSION ||--o{ CHOICE_LOG : contains
    GAME_SESSION ||--o{ WORLD_STATE : has
    GAME_SESSION ||--o{ REGION_STATE : has
    GAME_SESSION ||--o{ TIME_ALLOCATION : has
    WORLD_STATE ||--o{ STATE_HISTORY : has
    REGION_STATE ||--o{ LOCATION_STATE : has
    
    USER {
        uuid id PK
        string username UK
        string email UK
        string password_hash
        timestamp created_at
        timestamp updated_at
    }
    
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
    
    WORLD_STATE {
        uuid id PK
        uuid session_id FK
        json global_state
        json consequence_queue
        timestamp created_at
        timestamp updated_at
    }
    
    REGION_STATE {
        uuid id PK
        uuid session_id FK
        string region_id
        json region_state
        json visual_changes
        timestamp created_at
        timestamp updated_at
    }
    
    LOCATION_STATE {
        uuid id PK
        uuid region_state_id FK
        string location_id
        json location_state
        timestamp created_at
        timestamp updated_at
    }
    
    TIME_ALLOCATION {
        uuid id PK
        uuid session_id FK
        date allocation_date
        int total_attention_points
        int used_attention_points
        json activities
        timestamp created_at
        timestamp updated_at
    }
    
    STATE_HISTORY {
        uuid id PK
        uuid world_state_id FK
        string change_type
        json previous_state
        json new_state
        string trigger
        timestamp created_at
    }
```

### New Database Tables

#### world_states

```sql
CREATE TABLE world_states (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
    global_state JSONB NOT NULL DEFAULT '{}',
    consequence_queue JSONB NOT NULL DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(session_id)
);

CREATE INDEX idx_world_states_session_id ON world_states(session_id);
```

#### region_states

```sql
CREATE TABLE region_states (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
    region_id VARCHAR(50) NOT NULL,
    region_state JSONB NOT NULL DEFAULT '{}',
    visual_changes JSONB NOT NULL DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(session_id, region_id)
);

CREATE INDEX idx_region_states_session_id ON region_states(session_id);
CREATE INDEX idx_region_states_region_id ON region_states(region_id);
```

#### location_states

```sql
CREATE TABLE location_states (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    region_state_id UUID NOT NULL REFERENCES region_states(id) ON DELETE CASCADE,
    location_id VARCHAR(100) NOT NULL,
    location_state JSONB NOT NULL DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(region_state_id, location_id)
);

CREATE INDEX idx_location_states_region_state_id ON location_states(region_state_id);
```

#### time_allocations

```sql
CREATE TABLE time_allocations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
    allocation_date DATE NOT NULL,
    total_attention_points INTEGER NOT NULL DEFAULT 5 CHECK (total_attention_points > 0),
    used_attention_points INTEGER NOT NULL DEFAULT 0 CHECK (used_attention_points >= 0),
    activities JSONB NOT NULL DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(session_id, allocation_date)
);

CREATE INDEX idx_time_allocations_session_id ON time_allocations(session_id);
CREATE INDEX idx_time_allocations_date ON time_allocations(allocation_date DESC);
```

#### state_history

```sql
CREATE TABLE state_history (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    world_state_id UUID NOT NULL REFERENCES world_states(id) ON DELETE CASCADE,
    change_type VARCHAR(50) NOT NULL, -- 'immediate', 'short_term', 'long_term', 'ripple'
    previous_state JSONB,
    new_state JSONB NOT NULL,
    trigger VARCHAR(200) NOT NULL, -- 'player_choice', 'time_passage', 'consequence_propagation'
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_state_history_world_state_id ON state_history(world_state_id);
CREATE INDEX idx_state_history_created_at ON state_history(created_at DESC);
CREATE INDEX idx_state_history_change_type ON state_history(change_type);
```

### Enhanced Game State Structure (JSONB)

```typescript
interface GameState {
  // Phase 1-2 fields (unchanged)
  currentMentor: string | null;
  currentRegion: string | null;  // NEW
  dialogueState: {
    currentSequence: number;
    lastMentorMessage: string | null;
    lastPlayerInput: string | null;
  };
  choices: Array<{
    id: string;
    type: 'guided' | 'free_text';
    choiceText: string;
    timestamp: string;
    context: string;
  }>;
  relationships: Record<string, RelationshipData>;
  philosophicalProfile: PhilosophicalProfileData;
  
  // Phase 3 fields
  worldState: WorldStateData;
  timeAllocation: TimeAllocationData;
}

interface WorldStateData {
  globalState: Record<string, any>;
  consequenceQueue: Array<{
    id: string;
    type: 'immediate' | 'short_term' | 'long_term' | 'ripple';
    trigger: string;
    effects: Array<{
      regionId: string;
      locationId?: string;
      changes: Record<string, any>;
    }>;
    scheduledFor?: string;  // ISO timestamp for delayed consequences
  }>;
  lastUpdated: string;
}

interface RegionStateData {
  regionId: string;
  state: Record<string, any>;
  visualChanges: Array<{
    id: string;
    description: string;
    visualIndicator: string;  // e.g., "new_building", "changed_landscape"
    timestamp: string;
  }>;
  locations: Record<string, LocationStateData>;
  lastUpdated: string;
}

interface LocationStateData {
  locationId: string;
  state: Record<string, any>;
  visited: boolean;
  visitCount: number;
  lastVisited: string | null;
}

interface TimeAllocationData {
  currentDate: string;  // ISO date
  totalAttentionPoints: number;  // Default: 5
  usedAttentionPoints: number;
  activities: Array<{
    id: string;
    type: 'dialogue' | 'exploration' | 'travel' | 'reflection';
    cost: number;
    regionId?: string;
    mentorId?: string;
    timestamp: string;
  }>;
  lastReset: string;  // ISO timestamp when attention points were last reset
}
```

### Region Definitions

**Region IDs:**
- `mountain_monasteries` - Buddhist/Zen region
- `coastal_cities` - Confucian region
- `open_grasslands` - Existentialist region

**Location Structure:**
Each region contains multiple locations (e.g., "Temple Garden", "Market Square", "Meditation Hall")

---

## API Specifications

### Base URL

- **Development:** `http://localhost:8000`
- **Production:** `https://api.arth.game` (TBD)

### Authentication

All endpoints except `/api/auth/*` require JWT authentication via `Authorization: Bearer <token>` header.

### New API Endpoints

#### Region Endpoints

##### GET /api/regions

Get list of all available regions.

**Response (200):**
```json
{
  "regions": [
    {
      "id": "mountain_monasteries",
      "name": "Mountain Monasteries",
      "description": "Ancient Buddhist temples nestled in misty peaks",
      "philosophy": "buddhism",
      "mentor_id": "kenji",
      "available": true,
      "locations": [
        {
          "id": "temple_garden",
          "name": "Temple Garden",
          "description": "A peaceful meditation space"
        }
      ]
    }
  ]
}
```

##### GET /api/regions/{region_id}

Get detailed information about a specific region.

**Response (200):**
```json
{
  "id": "mountain_monasteries",
  "name": "Mountain Monasteries",
  "description": "Ancient Buddhist temples nestled in misty peaks",
  "philosophy": "buddhism",
  "mentor_id": "kenji",
  "culture": "Zen Buddhist monastic tradition",
  "visual_style": "Serene mountain landscapes, stone temples, mist",
  "locations": [...]
}
```

##### GET /api/regions/{session_id}/current

Get the current region for a session.

**Response (200):**
```json
{
  "current_region_id": "mountain_monasteries",
  "region": {
    "id": "mountain_monasteries",
    "name": "Mountain Monasteries",
    ...
  }
}
```

##### POST /api/regions/{session_id}/travel

Travel to a different region.

**Request:**
```json
{
  "region_id": "coastal_cities",
  "location_id": "market_square"  // optional
}
```

**Response (200):**
```json
{
  "success": true,
  "new_region_id": "coastal_cities",
  "attention_cost": 1,
  "remaining_attention": 4,
  "message": "You travel to the Coastal Trade Cities"
}
```

**Errors:**
- `400`: Insufficient attention points
- `404`: Region not found

#### World State Endpoints

##### GET /api/world-state/{session_id}

Get the current world state for a session.

**Response (200):**
```json
{
  "id": "uuid",
  "session_id": "uuid",
  "global_state": {
    "days_passed": 5,
    "major_events": [],
    "global_mood": "contemplative"
  },
  "consequence_queue": [
    {
      "id": "cons_123",
      "type": "short_term",
      "trigger": "player_choice",
      "effects": [
        {
          "region_id": "mountain_monasteries",
          "location_id": "temple_garden",
          "changes": {
            "new_feature": "meditation_path",
            "description": "A new path has been cleared"
          }
        }
      ],
      "scheduled_for": "2025-01-15T10:00:00Z"
    }
  ],
  "created_at": "2025-01-10T10:00:00Z",
  "updated_at": "2025-01-10T15:30:00Z"
}
```

##### POST /api/world-state/{session_id}/update

Update world state (typically called after a choice).

**Request:**
```json
{
  "trigger": "player_choice",
  "choice_id": "choice_123",
  "consequences": [
    {
      "type": "immediate",
      "effects": [
        {
          "region_id": "mountain_monasteries",
          "changes": {
            "temple_attitude": "more_welcoming"
          }
        }
      ]
    }
  ]
}
```

**Response (200):**
```json
{
  "success": true,
  "world_state": {
    "id": "uuid",
    "global_state": {...},
    "consequence_queue": [...]
  },
  "applied_consequences": [
    {
      "type": "immediate",
      "effects": [...]
    }
  ]
}
```

#### Region State Endpoints

##### GET /api/region-state/{session_id}/{region_id}

Get the state of a specific region.

**Response (200):**
```json
{
  "id": "uuid",
  "session_id": "uuid",
  "region_id": "mountain_monasteries",
  "region_state": {
    "mood": "peaceful",
    "temple_attitude": "welcoming",
    "visitor_count": 3
  },
  "visual_changes": [
    {
      "id": "change_1",
      "description": "A new meditation path has been cleared",
      "visual_indicator": "new_path",
      "timestamp": "2025-01-10T12:00:00Z"
    }
  ],
  "locations": {
    "temple_garden": {
      "location_id": "temple_garden",
      "state": {
        "visited": true,
        "visit_count": 2,
        "last_visited": "2025-01-10T14:00:00Z"
      }
    }
  },
  "created_at": "2025-01-10T10:00:00Z",
  "updated_at": "2025-01-10T15:30:00Z"
}
```

##### GET /api/region-state/{session_id}/{region_id}/history

Get the change history for a region.

**Response (200):**
```json
{
  "region_id": "mountain_monasteries",
  "history": [
    {
      "id": "hist_1",
      "change_type": "immediate",
      "description": "New meditation path cleared",
      "timestamp": "2025-01-10T12:00:00Z",
      "trigger": "player_choice"
    }
  ]
}
```

#### Time Management Endpoints

##### GET /api/time/{session_id}/status

Get current time/attention allocation status.

**Response (200):**
```json
{
  "id": "uuid",
  "session_id": "uuid",
  "allocation_date": "2025-01-10",
  "total_attention_points": 5,
  "used_attention_points": 2,
  "remaining_attention_points": 3,
  "activities": [
    {
      "id": "act_1",
      "type": "dialogue",
      "cost": 1,
      "region_id": "mountain_monasteries",
      "mentor_id": "kenji",
      "timestamp": "2025-01-10T10:00:00Z"
    },
    {
      "id": "act_2",
      "type": "travel",
      "cost": 1,
      "region_id": "coastal_cities",
      "timestamp": "2025-01-10T11:00:00Z"
    }
  ],
  "can_perform_activity": true,
  "next_reset": "2025-01-11T00:00:00Z"
}
```

##### POST /api/time/{session_id}/allocate

Allocate attention points for an activity.

**Request:**
```json
{
  "activity_type": "dialogue",
  "cost": 1,
  "region_id": "mountain_monasteries",
  "mentor_id": "kenji"
}
```

**Response (200):**
```json
{
  "success": true,
  "activity_id": "act_123",
  "remaining_attention_points": 2,
  "message": "Attention allocated for dialogue with Kenji"
}
```

**Errors:**
- `400`: Insufficient attention points
- `400`: Invalid activity type or cost

##### POST /api/time/{session_id}/reset

Reset attention points for a new day (admin/testing endpoint).

**Response (200):**
```json
{
  "success": true,
  "new_date": "2025-01-11",
  "attention_points": 5,
  "message": "Day reset, attention points restored"
}
```

#### Enhanced Dialogue Endpoints

##### POST /api/dialogue/start (Enhanced)

Start a dialogue with a mentor (now includes region context).

**Request:**
```json
{
  "session_id": "uuid",
  "mentor_id": "kenji",
  "region_id": "mountain_monasteries",
  "location_id": "temple_garden",
  "context": "first_meeting"
}
```

**Response (200):**
```json
{
  "dialogue_id": "uuid",
  "mentor_message": "The path is empty, yet full. What brings you to these mountains?",
  "options": [...],
  "sequence_number": 1,
  "region_context": {
    "region_id": "mountain_monasteries",
    "location_id": "temple_garden",
    "region_mood": "peaceful"
  },
  "relationship_context": {...},
  "attention_cost": 1,
  "remaining_attention": 4,
  "metadata": {...}
}
```

##### POST /api/dialogue/respond (Enhanced)

Send player response (now includes world state updates).

**Request:**
```json
{
  "session_id": "uuid",
  "mentor_id": "kenji",
  "region_id": "mountain_monasteries",
  "player_input": "I seek to understand impermanence",
  "input_type": "guided",
  "choice_id": "opt_1",
  "sequence_number": 1
}
```

**Response (200):**
```json
{
  "dialogue_id": "uuid",
  "mentor_message": "To understand impermanence, you must first see what you cling to...",
  "options": [...],
  "sequence_number": 2,
  "relationship_update": {...},
  "profile_update": {...},
  "world_state_update": {
    "consequences_applied": [
      {
        "type": "immediate",
        "region_id": "mountain_monasteries",
        "changes": {
          "temple_understanding": "increased"
        }
      }
    ]
  },
  "metadata": {...}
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
│   │   │   ├── GameState.ts
│   │   │   └── types.ts
│   │   ├── dialogue/
│   │   │   ├── DialogueEngine.ts
│   │   │   └── types.ts
│   │   ├── choices/
│   │   │   ├── ChoiceSystem.ts
│   │   │   └── types.ts
│   │   ├── relationships/
│   │   │   ├── RelationshipTracker.ts
│   │   │   └── types.ts
│   │   ├── profile/
│   │   │   ├── PhilosophicalProfile.ts
│   │   │   └── types.ts
│   │   ├── worldState/          # NEW
│   │   │   ├── WorldStateManager.ts
│   │   │   ├── ConsequenceCalculator.ts
│   │   │   └── types.ts
│   │   ├── regions/             # NEW
│   │   │   ├── RegionManager.ts
│   │   │   ├── LocationManager.ts
│   │   │   └── types.ts
│   │   └── time/                # NEW
│   │       ├── TimeManager.ts
│   │       ├── AttentionAllocator.ts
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
│   │   │   ├── regions.ts        # NEW
│   │   │   ├── worldState.ts     # NEW
│   │   │   └── time.ts            # NEW
│   │   └── storage/
│   │       └── tokenStorage.ts
│   ├── ui/
│   │   ├── components/
│   │   │   ├── common/
│   │   │   ├── dialogue/
│   │   │   ├── choices/
│   │   │   ├── relationships/
│   │   │   ├── profile/
│   │   │   ├── mentors/
│   │   │   ├── regions/          # NEW
│   │   │   │   ├── RegionMap.tsx
│   │   │   │   ├── RegionCard.tsx
│   │   │   │   ├── RegionView.tsx
│   │   │   │   └── LocationCard.tsx
│   │   │   ├── worldState/       # NEW
│   │   │   │   ├── WorldStateView.tsx
│   │   │   │   ├── ConsequenceFeedback.tsx
│   │   │   │   └── StateChangeIndicator.tsx
│   │   │   └── time/              # NEW
│   │   │       ├── TimeAllocationView.tsx
│   │   │       ├── AttentionPointsDisplay.tsx
│   │   │       └── ActivityCostIndicator.tsx
│   │   ├── screens/
│   │   │   ├── LoginScreen.tsx
│   │   │   ├── MainMenuScreen.tsx
│   │   │   ├── GameScreen.tsx
│   │   │   ├── MentorSelectionScreen.tsx
│   │   │   ├── RelationshipScreen.tsx
│   │   │   ├── ProfileScreen.tsx
│   │   │   ├── RegionSelectionScreen.tsx  # NEW
│   │   │   ├── TimeManagementScreen.tsx    # NEW
│   │   │   └── WorldStateScreen.tsx        # NEW
│   │   └── hooks/
│   │       ├── useAuth.ts
│   │       ├── useGameSession.ts
│   │       ├── useDialogue.ts
│   │       ├── useRelationships.ts
│   │       ├── useProfile.ts
│   │       ├── useMentors.ts
│   │       ├── useRegions.ts                # NEW
│   │       ├── useWorldState.ts             # NEW
│   │       └── useTime.ts                   # NEW
│   ├── store/
│   │   ├── authStore.ts
│   │   ├── gameStore.ts
│   │   ├── dialogueStore.ts
│   │   ├── relationshipStore.ts
│   │   ├── profileStore.ts
│   │   ├── regionStore.ts                   # NEW
│   │   ├── worldStateStore.ts               # NEW
│   │   └── timeStore.ts                     # NEW
│   └── types/
│       ├── api.ts
│       ├── game.ts
│       ├── dialogue.ts
│       ├── relationships.ts
│       ├── profile.ts
│       ├── regions.ts                       # NEW
│       ├── worldState.ts                    # NEW
│       └── time.ts                          # NEW
```

### New Core Logic Classes

#### WorldStateManager Class

```typescript
// src/core/worldState/WorldStateManager.ts

import { WorldStateData, Consequence } from './types';

export class WorldStateManager {
  private worldState: WorldStateData;

  constructor(initialState?: WorldStateData) {
    this.worldState = initialState || this.createDefault();
  }

  getWorldState(): WorldStateData {
    return { ...this.worldState };
  }

  applyConsequence(consequence: Consequence): void {
    // Apply immediate consequences
    if (consequence.type === 'immediate') {
      this.applyEffects(consequence.effects);
    } else {
      // Queue delayed consequences
      this.worldState.consequenceQueue.push(consequence);
    }
    
    this.worldState.lastUpdated = new Date().toISOString();
  }

  processConsequenceQueue(): void {
    const now = new Date();
    const ready = this.worldState.consequenceQueue.filter(
      cons => cons.scheduledFor && new Date(cons.scheduledFor) <= now
    );
    
    ready.forEach(cons => {
      this.applyEffects(cons.effects);
      this.worldState.consequenceQueue = this.worldState.consequenceQueue.filter(
        c => c.id !== cons.id
      );
    });
  }

  private applyEffects(effects: Array<{ regionId: string; changes: Record<string, any> }>): void {
    effects.forEach(effect => {
      if (!this.worldState.globalState[effect.regionId]) {
        this.worldState.globalState[effect.regionId] = {};
      }
      Object.assign(this.worldState.globalState[effect.regionId], effect.changes);
    });
  }

  private createDefault(): WorldStateData {
    return {
      globalState: {},
      consequenceQueue: [],
      lastUpdated: new Date().toISOString(),
    };
  }
}
```

#### RegionManager Class

```typescript
// src/core/regions/RegionManager.ts

import { RegionStateData, LocationStateData } from './types';

export class RegionManager {
  private regions: Map<string, RegionStateData>;

  constructor(initialRegions?: Record<string, RegionStateData>) {
    this.regions = new Map();
    if (initialRegions) {
      Object.entries(initialRegions).forEach(([regionId, data]) => {
        this.regions.set(regionId, data);
      });
    }
  }

  getRegion(regionId: string): RegionStateData | null {
    return this.regions.get(regionId) || null;
  }

  getAllRegions(): Record<string, RegionStateData> {
    const result: Record<string, RegionStateData> = {};
    this.regions.forEach((data, regionId) => {
      result[regionId] = data;
    });
    return result;
  }

  updateRegionState(regionId: string, changes: Record<string, any>): void {
    const region = this.regions.get(regionId) || this.createDefault(regionId);
    Object.assign(region.state, changes);
    region.lastUpdated = new Date().toISOString();
    this.regions.set(regionId, region);
  }

  addVisualChange(regionId: string, change: { description: string; visualIndicator: string }): void {
    const region = this.regions.get(regionId);
    if (!region) return;
    
    region.visualChanges.push({
      id: `change_${Date.now()}`,
      description: change.description,
      visualIndicator: change.visualIndicator,
      timestamp: new Date().toISOString(),
    });
  }

  visitLocation(regionId: string, locationId: string): void {
    const region = this.regions.get(regionId);
    if (!region) return;
    
    if (!region.locations[locationId]) {
      region.locations[locationId] = {
        locationId,
        state: {},
        visited: false,
        visitCount: 0,
        lastVisited: null,
      };
    }
    
    const location = region.locations[locationId];
    location.visited = true;
    location.visitCount++;
    location.lastVisited = new Date().toISOString();
  }

  private createDefault(regionId: string): RegionStateData {
    return {
      regionId,
      state: {},
      visualChanges: [],
      locations: {},
      lastUpdated: new Date().toISOString(),
    };
  }
}
```

#### TimeManager Class

```typescript
// src/core/time/TimeManager.ts

import { TimeAllocationData, Activity } from './types';

export class TimeManager {
  private allocation: TimeAllocationData;

  constructor(initialAllocation?: TimeAllocationData) {
    this.allocation = initialAllocation || this.createDefault();
  }

  getAllocation(): TimeAllocationData {
    return { ...this.allocation };
  }

  canPerformActivity(cost: number): boolean {
    return this.allocation.usedAttentionPoints + cost <= this.allocation.totalAttentionPoints;
  }

  allocateActivity(activity: Activity): boolean {
    if (!this.canPerformActivity(activity.cost)) {
      return false;
    }
    
    this.allocation.usedAttentionPoints += activity.cost;
    this.allocation.activities.push({
      ...activity,
      id: `act_${Date.now()}`,
      timestamp: new Date().toISOString(),
    });
    
    return true;
  }

  resetDay(): void {
    const tomorrow = new Date(this.allocation.currentDate);
    tomorrow.setDate(tomorrow.getDate() + 1);
    
    this.allocation = {
      currentDate: tomorrow.toISOString().split('T')[0],
      totalAttentionPoints: 5,
      usedAttentionPoints: 0,
      activities: [],
      lastReset: new Date().toISOString(),
    };
  }

  getRemainingPoints(): number {
    return this.allocation.totalAttentionPoints - this.allocation.usedAttentionPoints;
  }

  private createDefault(): TimeAllocationData {
    return {
      currentDate: new Date().toISOString().split('T')[0],
      totalAttentionPoints: 5,
      usedAttentionPoints: 0,
      activities: [],
      lastReset: new Date().toISOString(),
    };
  }
}
```

### New UI Components

#### RegionMap Component

```typescript
// src/ui/components/regions/RegionMap.tsx

import { useRegions } from '@/ui/hooks/useRegions';
import { useWorldState } from '@/ui/hooks/useWorldState';

export function RegionMap({ onRegionSelect }: { onRegionSelect: (regionId: string) => void }) {
  const { regions, currentRegion } = useRegions();
  const { worldState } = useWorldState();

  return (
    <div className="region-map">
      <h2>World Map</h2>
      <div className="map-container">
        {regions.map(region => (
          <RegionCard
            key={region.id}
            region={region}
            isCurrent={region.id === currentRegion?.id}
            hasChanges={worldState.regionStates[region.id]?.visualChanges.length > 0}
            onClick={() => onRegionSelect(region.id)}
          />
        ))}
      </div>
    </div>
  );
}
```

#### TimeAllocationView Component

```typescript
// src/ui/components/time/TimeAllocationView.tsx

import { useTime } from '@/ui/hooks/useTime';

export function TimeAllocationView() {
  const { allocation, canPerformActivity } = useTime();

  return (
    <div className="time-allocation-view">
      <h3>Attention Points</h3>
      <div className="attention-display">
        <span className="remaining">{allocation.remainingAttentionPoints}</span>
        <span className="separator">/</span>
        <span className="total">{allocation.totalAttentionPoints}</span>
      </div>
      <div className="activities-list">
        <h4>Today's Activities</h4>
        {allocation.activities.map(activity => (
          <div key={activity.id} className="activity-item">
            <span>{activity.type}</span>
            <span>-{activity.cost} points</span>
          </div>
        ))}
      </div>
      {!canPerformActivity(1) && (
        <div className="warning">No attention points remaining. Rest to restore points.</div>
      )}
    </div>
  );
}
```

### Enhanced State Management

#### Region Store

```typescript
// src/store/regionStore.ts

import { create } from 'zustand';
import { regionsApi } from '@/services/api/regions';
import { RegionManager } from '@/core/regions/RegionManager';

interface RegionStore {
  manager: RegionManager | null;
  currentRegionId: string | null;
  isLoading: boolean;
  error: string | null;

  loadRegions: (sessionId: string) => Promise<void>;
  setCurrentRegion: (regionId: string) => void;
  travelToRegion: (sessionId: string, regionId: string) => Promise<void>;
}

export const useRegionStore = create<RegionStore>((set, get) => ({
  manager: null,
  currentRegionId: null,
  isLoading: false,
  error: null,

  loadRegions: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const response = await regionsApi.getRegions();
      const manager = new RegionManager();
      // Initialize regions from response
      set({ manager, isLoading: false });
    } catch (error: any) {
      set({ error: error.message, isLoading: false });
    }
  },

  setCurrentRegion: (regionId: string) => {
    set({ currentRegionId: regionId });
  },

  travelToRegion: async (sessionId: string, regionId: string) => {
    const { manager } = get();
    if (!manager) return;

    try {
      await regionsApi.travel(sessionId, regionId);
      set({ currentRegionId: regionId });
    } catch (error: any) {
      set({ error: error.message });
    }
  },
}));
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
│   │       ├── regions.py          # NEW
│   │       ├── world_state.py     # NEW
│   │       └── time.py             # NEW
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── session_service.py
│   │   ├── dialogue_service.py
│   │   ├── llm_service.py
│   │   ├── relationship_service.py
│   │   ├── profile_service.py
│   │   ├── region_service.py       # NEW
│   │   ├── world_state_service.py  # NEW
│   │   ├── time_service.py         # NEW
│   │   └── consequence_service.py  # NEW
│   ├── models/
│   │   ├── user.py
│   │   ├── session.py
│   │   ├── dialogue.py
│   │   ├── relationship.py
│   │   ├── profile.py
│   │   ├── choice.py
│   │   ├── region.py               # NEW
│   │   ├── world_state.py          # NEW
│   │   └── time.py                 # NEW
│   └── database/
│       └── repositories/
│           ├── user_repo.py
│           ├── session_repo.py
│           ├── dialogue_repo.py
│           ├── relationship_repo.py
│           ├── profile_repo.py
│           ├── choice_repo.py
│           ├── region_repo.py       # NEW
│           ├── world_state_repo.py  # NEW
│           └── time_repo.py        # NEW
├── data/
│   ├── mentors/
│   │   ├── marcus.json
│   │   ├── kenji.json
│   │   └── sage.json
│   └── regions/                     # NEW
│       ├── mountain_monasteries.json
│       ├── coastal_cities.json
│       └── open_grasslands.json
```

### New Service: WorldStateService

```python
# app/services/world_state_service.py

from typing import Optional, List, Dict
from app.database.repositories.world_state_repo import WorldStateRepository
from app.models.world_state import WorldState, Consequence

class WorldStateService:
    def __init__(self, world_state_repo: WorldStateRepository):
        self.world_state_repo = world_state_repo
    
    async def get_world_state(self, session_id: str) -> Optional[WorldState]:
        return await self.world_state_repo.get_by_session(session_id)
    
    async def create_world_state(self, session_id: str) -> WorldState:
        return await self.world_state_repo.create(
            session_id=session_id,
            global_state={},
            consequence_queue=[]
        )
    
    async def update_world_state(
        self,
        session_id: str,
        consequences: List[Consequence]
    ) -> WorldState:
        world_state = await self.get_world_state(session_id)
        if not world_state:
            world_state = await self.create_world_state(session_id)
        
        # Apply immediate consequences
        immediate = [c for c in consequences if c.type == 'immediate']
        for cons in immediate:
            self._apply_consequence(world_state, cons)
        
        # Queue delayed consequences
        delayed = [c for c in consequences if c.type != 'immediate']
        world_state.consequence_queue.extend(delayed)
        
        return await self.world_state_repo.update(world_state.id, {
            "global_state": world_state.global_state,
            "consequence_queue": world_state.consequence_queue
        })
    
    def _apply_consequence(self, world_state: WorldState, consequence: Consequence):
        for effect in consequence.effects:
            region_id = effect.region_id
            if region_id not in world_state.global_state:
                world_state.global_state[region_id] = {}
            world_state.global_state[region_id].update(effect.changes)
```

### New Service: RegionService

```python
# app/services/region_service.py

from typing import Optional, List
from app.database.repositories.region_repo import RegionRepository
from app.models.region import RegionState

class RegionService:
    def __init__(self, region_repo: RegionRepository):
        self.region_repo = region_repo
    
    async def get_region_state(
        self,
        session_id: str,
        region_id: str
    ) -> Optional[RegionState]:
        return await self.region_repo.get_by_region(session_id, region_id)
    
    async def create_region_state(
        self,
        session_id: str,
        region_id: str
    ) -> RegionState:
        return await self.region_repo.create(
            session_id=session_id,
            region_id=region_id,
            region_state={},
            visual_changes=[]
        )
    
    async def update_region_state(
        self,
        session_id: str,
        region_id: str,
        changes: Dict,
        visual_change: Optional[Dict] = None
    ) -> RegionState:
        region_state = await self.get_region_state(session_id, region_id)
        if not region_state:
            region_state = await self.create_region_state(session_id, region_id)
        
        region_state.region_state.update(changes)
        
        if visual_change:
            region_state.visual_changes.append({
                "id": f"change_{len(region_state.visual_changes) + 1}",
                "description": visual_change.get("description"),
                "visual_indicator": visual_change.get("visual_indicator"),
                "timestamp": datetime.utcnow().isoformat()
            })
        
        return await self.region_repo.update(region_state.id, {
            "region_state": region_state.region_state,
            "visual_changes": region_state.visual_changes
        })
```

### New Service: TimeService

```python
# app/services/time_service.py

from typing import Optional
from datetime import date, datetime
from app.database.repositories.time_repo import TimeAllocationRepository
from app.models.time import TimeAllocation

class TimeService:
    def __init__(self, time_repo: TimeAllocationRepository):
        self.time_repo = time_repo
    
    async def get_time_allocation(
        self,
        session_id: str,
        allocation_date: Optional[date] = None
    ) -> Optional[TimeAllocation]:
        if not allocation_date:
            allocation_date = date.today()
        return await self.time_repo.get_by_date(session_id, allocation_date)
    
    async def create_time_allocation(
        self,
        session_id: str,
        allocation_date: date
    ) -> TimeAllocation:
        return await self.time_repo.create(
            session_id=session_id,
            allocation_date=allocation_date,
            total_attention_points=5,
            used_attention_points=0,
            activities=[]
        )
    
    async def allocate_activity(
        self,
        session_id: str,
        activity_type: str,
        cost: int,
        region_id: Optional[str] = None,
        mentor_id: Optional[str] = None
    ) -> TimeAllocation:
        today = date.today()
        allocation = await self.get_time_allocation(session_id, today)
        
        if not allocation:
            allocation = await self.create_time_allocation(session_id, today)
        
        if allocation.used_attention_points + cost > allocation.total_attention_points:
            raise ValueError("Insufficient attention points")
        
        allocation.used_attention_points += cost
        allocation.activities.append({
            "id": f"act_{len(allocation.activities) + 1}",
            "type": activity_type,
            "cost": cost,
            "region_id": region_id,
            "mentor_id": mentor_id,
            "timestamp": datetime.utcnow().isoformat()
        })
        
        return await self.time_repo.update(allocation.id, {
            "used_attention_points": allocation.used_attention_points,
            "activities": allocation.activities
        })
```

### New Service: ConsequenceService

```python
# app/services/consequence_service.py

from typing import List, Dict
from app.services.world_state_service import WorldStateService
from app.services.region_service import RegionService
from app.models.world_state import Consequence

class ConsequenceService:
    def __init__(
        self,
        world_state_service: WorldStateService,
        region_service: RegionService
    ):
        self.world_state_service = world_state_service
        self.region_service = region_service
    
    async def calculate_consequences(
        self,
        session_id: str,
        choice_id: str,
        choice_text: str,
        context: str
    ) -> List[Consequence]:
        """Calculate consequences based on player choice"""
        consequences = []
        
        # Example: Immediate consequence
        if "help" in choice_text.lower():
            consequences.append(Consequence(
                type="immediate",
                trigger="player_choice",
                effects=[{
                    "region_id": context.get("region_id"),
                    "changes": {"help_given": True}
                }]
            ))
        
        # Example: Short-term consequence (scheduled)
        if "promise" in choice_text.lower():
            consequences.append(Consequence(
                type="short_term",
                trigger="player_choice",
                effects=[{
                    "region_id": context.get("region_id"),
                    "changes": {"promise_made": True}
                }],
                scheduled_for=datetime.utcnow() + timedelta(days=1)
            ))
        
        return consequences
    
    async def apply_consequences(
        self,
        session_id: str,
        consequences: List[Consequence]
    ) -> Dict:
        """Apply consequences to world and region states"""
        applied = []
        
        for consequence in consequences:
            if consequence.type == "immediate":
                # Apply immediately
                await self.world_state_service.update_world_state(
                    session_id, [consequence]
                )
                
                # Update region states
                for effect in consequence.effects:
                    await self.region_service.update_region_state(
                        session_id,
                        effect.region_id,
                        effect.changes,
                        visual_change=effect.get("visual_change")
                    )
                
                applied.append(consequence)
            else:
                # Queue for later
                await self.world_state_service.update_world_state(
                    session_id, [consequence]
                )
        
        return {"applied": applied, "queued": len(consequences) - len(applied)}
```

---

## LLM Integration Design

### Enhanced System Prompt Template

The LLM service now includes region context in dialogue generation:

```python
# app/services/llm_service.py

def _build_system_prompt(self, mentor_id: str, context: DialogueContext) -> str:
    base_prompt = self._get_base_prompt(mentor_id)
    
    # Add region context
    region_context = f"""
    CURRENT REGION: {context.region_id}
    LOCATION: {context.location_id}
    REGION MOOD: {context.region_mood}
    
    The player is in {context.region_id}, specifically at {context.location_id}.
    Consider the regional context when responding. Reference the environment,
    culture, and atmosphere naturally in your dialogue.
    """
    
    # Add relationship context (from Phase 2)
    relationship_context = f"""
    RELATIONSHIP LEVEL: {context.relationship_level}
    UNDERSTANDING: {context.understanding}/100
    TRUST: {context.trust}/100
    """
    
    # Add world state context
    world_state_context = ""
    if context.world_state_changes:
        world_state_context = f"""
    RECENT WORLD CHANGES:
    {self._format_world_changes(context.world_state_changes)}
    """
    
    return base_prompt.format(
        region_context=region_context,
        relationship_context=relationship_context,
        world_state_context=world_state_context,
        context=context.context,
        conversation_history=self._format_history(context.conversation_history)
    )
```

### Region-Aware Dialogue Generation

Mentors now reference their regional context:

- **Mountain Monasteries:** References to mountains, temples, meditation, nature
- **Coastal Cities:** References to trade, commerce, community, order
- **Open Grasslands:** References to freedom, open spaces, creation, expression

---

## Data Models & Types

### TypeScript Types

```typescript
// src/types/regions.ts

export interface Region {
  id: string;
  name: string;
  description: string;
  philosophy: string;
  mentor_id: string;
  culture: string;
  visual_style: string;
  locations: Location[];
}

export interface Location {
  id: string;
  name: string;
  description: string;
}

// src/types/worldState.ts

export interface Consequence {
  id: string;
  type: 'immediate' | 'short_term' | 'long_term' | 'ripple';
  trigger: string;
  effects: Array<{
    regionId: string;
    locationId?: string;
    changes: Record<string, any>;
  }>;
  scheduledFor?: string;
}

// src/types/time.ts

export interface Activity {
  id: string;
  type: 'dialogue' | 'exploration' | 'travel' | 'reflection';
  cost: number;
  regionId?: string;
  mentorId?: string;
  timestamp: string;
}
```

### Python Models

```python
# app/models/region.py

class RegionState(Base):
    __tablename__ = "region_states"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id"), nullable=False)
    region_id = Column(String(50), nullable=False)
    region_state = Column(JSON, nullable=False, default=dict)
    visual_changes = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

# app/models/world_state.py

class WorldState(Base):
    __tablename__ = "world_states"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id"), nullable=False, unique=True)
    global_state = Column(JSON, nullable=False, default=dict)
    consequence_queue = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
```

---

## UI/UX Specifications

### Design Principles

1. **Spatial Clarity:** Clear visual distinction between regions
2. **Change Visibility:** Visual indicators for world state changes
3. **Time Awareness:** Attention points always visible but not intrusive
4. **Consequence Feedback:** Clear feedback when choices affect the world

### New UI Components

**Region Map:**
- Visual map showing all available regions
- Current region highlighted
- Visual indicators for regions with changes
- Click to travel between regions

**Time Allocation Display:**
- Always visible in game screen header
- Shows remaining/total attention points
- Activity cost previews before actions
- Warning when points are low

**Consequence Feedback:**
- Toast notifications for immediate consequences
- Visual change indicators on region cards
- History view for all world changes

### Color Palette Enhancements

Region-specific colors:
- **Mountain Monasteries:** Muted blues and grays (#6B7A8F, #8B9DC3)
- **Coastal Cities:** Warm oranges and browns (#D4A574, #C19A6B)
- **Open Grasslands:** Greens and golds (#9CAF88, #D4C5A9)

---

## Content Specifications

### Region Data Files

#### Mountain Monasteries (data/regions/mountain_monasteries.json)

```json
{
  "id": "mountain_monasteries",
  "name": "Mountain Monasteries",
  "description": "Ancient Buddhist temples nestled in misty peaks",
  "philosophy": "buddhism",
  "mentor_id": "kenji",
  "culture": "Zen Buddhist monastic tradition emphasizing meditation and impermanence",
  "visual_style": "Serene mountain landscapes, stone temples, mist, gardens",
  "locations": [
    {
      "id": "temple_garden",
      "name": "Temple Garden",
      "description": "A peaceful meditation space with carefully tended plants"
    },
    {
      "id": "meditation_hall",
      "name": "Meditation Hall",
      "description": "A quiet hall where monks practice zazen"
    }
  ]
}
```

#### Coastal Trade Cities (data/regions/coastal_cities.json)

```json
{
  "id": "coastal_cities",
  "name": "Coastal Trade Cities",
  "description": "Bustling port cities where commerce and tradition meet",
  "philosophy": "confucianism",
  "mentor_id": "lin",
  "culture": "Confucian values of duty, harmony, and social order",
  "visual_style": "Busy markets, organized streets, harbor views, traditional architecture",
  "locations": [
    {
      "id": "market_square",
      "name": "Market Square",
      "description": "The heart of commerce, where merchants and officials gather"
    }
  ]
}
```

#### Open Grasslands (data/regions/open_grasslands.json)

```json
{
  "id": "open_grasslands",
  "name": "Open Grasslands",
  "description": "Vast expanses where freedom and creativity flourish",
  "philosophy": "existentialism",
  "mentor_id": "sage",
  "culture": "Existentialist emphasis on individual freedom and meaning creation",
  "visual_style": "Wide open spaces, artistic installations, free-form structures",
  "locations": [
    {
      "id": "artists_camp",
      "name": "Artist's Camp",
      "description": "A gathering place for those who create their own meaning"
    }
  ]
}
```

### Consequence Definitions

**Immediate Consequences:**
- Visual changes appear immediately
- Dialogue reflects changes right away
- Region state updates instantly

**Short-term Consequences:**
- Scheduled for next session or day
- Examples: Building completion, NPC reactions, reputation changes

**Long-term Consequences:**
- Scheduled for multiple sessions later
- Examples: Regional transformations, major events, synthesis moments

**Ripple Effects:**
- Consequences that affect multiple regions
- Examples: Trade route changes, cultural exchange, philosophical spread

### Time Management Rules

- **Default:** 5 attention points per day
- **Dialogue:** 1 point per conversation
- **Travel:** 1 point per region change
- **Exploration:** 1 point per location visit
- **Reflection:** 0 points (unlimited, but may have other costs)

---

## Error Handling

### Enhanced Error Handling

Error handling follows Phase 2 patterns with additional considerations:

**Region Errors:**
- `404`: Region not found
- `400`: Invalid region_id
- `400`: Cannot travel (insufficient attention points)

**World State Errors:**
- `404`: World state not found
- `400`: Invalid consequence data
- `422`: Invalid state update format

**Time Management Errors:**
- `400`: Insufficient attention points
- `400`: Invalid activity type
- `400`: Invalid cost value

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

Security follows Phase 2 patterns with no significant changes:

- **Authentication:** JWT tokens required for all endpoints
- **Authorization:** Users can only access their own sessions and world states
- **Input Validation:** All region IDs, state updates, and time allocations validated
- **SQL Injection:** SQLAlchemy ORM prevents injection
- **Rate Limiting:** 100 requests/minute per IP (unchanged)

**New Validation Rules:**
- Region IDs must match known regions
- Attention point costs must be positive integers
- Consequence types must be valid enum values
- State updates must be valid JSON structures

---

## Testing Specifications

### Unit Tests

**Frontend:**
- WorldStateManager class methods
- RegionManager class methods
- TimeManager class methods
- Consequence calculation logic

**Backend:**
- WorldStateService methods
- RegionService methods
- TimeService methods
- ConsequenceService methods

### Integration Tests

- Region navigation flow
- World state persistence and updates
- Consequence propagation (immediate, short-term, long-term)
- Time allocation and reset
- Visual change tracking
- State history recording

### E2E Tests

- User travels between regions
- Choices create visible world changes
- Time management constrains activities
- Returning to regions shows changes
- Consequence queue processing

### Test Coverage Goals

- **Unit Tests:** 70% coverage
- **Integration Tests:** All critical paths covered
- **E2E Tests:** Main user flows

---

## Deployment Specifications

### Database Migrations

**New Migration: 004_add_regions_world_state_time.py**

```python
def upgrade():
    op.create_table('world_states', ...)
    op.create_table('region_states', ...)
    op.create_table('location_states', ...)
    op.create_table('time_allocations', ...)
    op.create_table('state_history', ...)
    op.add_column('game_sessions', 'current_region_id', ...)
    op.create_index(...)
```

### Environment Variables

No new environment variables required. Uses same configuration as Phase 2.

### Deployment Steps

1. Run database migrations
2. Deploy backend with new services
3. Deploy frontend with new components
4. Verify region data files are included
5. Test region navigation and world state endpoints
6. Verify time management system

### Rollback Plan

- Database migrations are reversible
- Backend can rollback to Phase 2 endpoints
- Frontend can hide new features with feature flags

---

## Conclusion

This design specification provides the detailed technical blueprint for Phase 3 implementation. All components, APIs, data models, and integration points are specified to enable development to begin immediately.

**Key Additions from Phase 2:**
1. Region system with 2-3 distinct regions
2. World state tracking and persistence
3. Time/attention management system
4. Consequence calculation and propagation
5. Visual change tracking for regions
6. Enhanced LLM prompts with region context
7. New UI components for region navigation and time management

**Next Steps:**
1. Review and approve this specification
2. Create database migrations for new tables
3. Implement backend services (WorldStateService, RegionService, TimeService)
4. Build frontend components (RegionMap, TimeAllocationView, etc.)
5. Create region data files
6. Begin Week 1-2 implementation tasks

---

**Document Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Ready for Implementation

