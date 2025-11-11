# ARTH Phase 2 - Detailed Design Specification

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Design Phase  
**Phase:** 2 - Multiple Mentors & Relationships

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

### Phase 2 Goals

Phase 2 expands the core gameplay loop established in Phase 1 by introducing:

1. **Multiple Mentors** - Players can interact with 3-4 different mentors (Marcus, Kenji, Sage, and optionally Lin)
2. **Relationship System** - Track understanding, trust, and impact levels with each mentor
3. **Relationship Progression** - Four relationship levels that unlock deeper dialogue and content
4. **Philosophical Profile** - Track player's alignment with different philosophical traditions
5. **Choice Impact** - Choices now meaningfully affect relationships and philosophical alignment
6. **Cross-Mentor References** - Mentors can reference conversations with other mentors
7. **Mentor Navigation** - UI for selecting and switching between mentors

### Success Criteria

- ✅ Player can interact with 3-4 different mentors
- ✅ Each mentor has distinct personality and philosophy
- ✅ Relationship levels affect dialogue depth and content
- ✅ Choices impact relationships meaningfully
- ✅ Philosophical profile tracks player alignment
- ✅ Cross-mentor dialogue references work naturally
- ✅ ~1-2 hours of playable content
- ✅ Zero critical bugs
- ✅ API response time < 300ms (non-LLM)
- ✅ LLM response time < 8s

### Scope Boundaries

**In Scope:**
- 3-4 mentors (Marcus, Kenji, Sage, optionally Lin)
- Relationship tracking system (understanding, trust, impact)
- Relationship progression (4 levels: Acquaintance → Student → Friend → Confidant)
- Philosophical profile tracking
- Choice impact on relationships
- Multi-mentor dialogue system
- Mentor selection/navigation UI
- Relationship visualization
- Cross-mentor conversation references

**Out of Scope (Future Phases):**
- Regions/world state (Phase 3)
- Time management system (Phase 3)
- Journal system (Phase 4)
- Free-text reasoning analysis (Phase 4)
- Synthesis crises (Phase 4)
- Legacy system (Phase 5)
- Creation system (Phase 5)

---

## System Architecture

### Phase 2 Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        A[React Frontend<br/>TypeScript]
        A1[UI Components]
        A2[Game Logic Core]
        A3[Zustand Store]
        A4[RelationshipTracker]
        A5[PhilosophicalProfile]
        A --> A1
        A --> A2
        A --> A3
        A2 --> A4
        A2 --> A5
    end
    
    subgraph "API Layer"
        B[FastAPI Backend<br/>Python]
        B1[Auth Router]
        B2[Session Router]
        B3[Dialogue Router]
        B4[Relationship Router]
        B5[Profile Router]
        B --> B1
        B --> B2
        B --> B3
        B --> B4
        B --> B5
    end
    
    subgraph "Service Layer"
        C1[Auth Service]
        C2[Session Service]
        C3[Dialogue Service]
        C4[LLM Service]
        C5[Relationship Service]
        C6[Profile Service]
        C7[Choice Impact Service]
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
    C3 --> C4
    C3 --> C7
    C5 --> C7
    C6 --> C7
    C1 --> D1
    C2 --> D1
    C3 --> D1
    C5 --> D1
    C6 --> D1
    C4 --> E1
    C4 --> D2
```

### Technology Stack

**Frontend:**
- React 18.2+ (unchanged from Phase 1)
- TypeScript 5.0+ (unchanged)
- Vite 5.0+ (unchanged)
- React Router 6.0+ (unchanged)
- Zustand 4.0+ (unchanged)
- Axios 1.0+ (unchanged)
- CSS Modules / Tailwind CSS (unchanged)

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
- Relationship tracking system
- Philosophical profile calculator
- Choice impact analyzer
- Multi-mentor dialogue context manager

---

## Database Design

### Phase 2 Schema

```mermaid
erDiagram
    USER ||--o{ GAME_SESSION : has
    GAME_SESSION ||--o{ DIALOGUE_LOG : contains
    GAME_SESSION ||--o{ RELATIONSHIP : has
    GAME_SESSION ||--o{ PHILOSOPHICAL_PROFILE : has
    GAME_SESSION ||--o{ CHOICE_LOG : contains
    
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
        timestamp created_at
        timestamp updated_at
        timestamp last_played_at
    }
    
    DIALOGUE_LOG {
        uuid id PK
        uuid session_id FK
        string mentor_id
        text mentor_message
        text player_input
        string input_type
        json choice_data
        json llm_metadata
        int sequence_number
        timestamp created_at
    }
    
    RELATIONSHIP {
        uuid id PK
        uuid session_id FK
        string mentor_id
        int understanding_level
        int trust_level
        int impact_level
        int relationship_level
        json progression_history
        timestamp created_at
        timestamp updated_at
    }
    
    PHILOSOPHICAL_PROFILE {
        uuid id PK
        uuid session_id FK
        json alignment_scores
        json choice_patterns
        json dominant_traditions
        timestamp created_at
        timestamp updated_at
    }
    
    CHOICE_LOG {
        uuid id PK
        uuid session_id FK
        string choice_id
        string choice_text
        string choice_type
        string context
        json impact_data
        timestamp created_at
    }
```

### New Database Tables

#### relationships

```sql
CREATE TABLE relationships (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
    mentor_id VARCHAR(50) NOT NULL,
    understanding_level INTEGER NOT NULL DEFAULT 0 CHECK (understanding_level >= 0 AND understanding_level <= 100),
    trust_level INTEGER NOT NULL DEFAULT 0 CHECK (trust_level >= 0 AND trust_level <= 100),
    impact_level INTEGER NOT NULL DEFAULT 0 CHECK (impact_level >= 0 AND impact_level <= 100),
    relationship_level INTEGER NOT NULL DEFAULT 1 CHECK (relationship_level >= 1 AND relationship_level <= 4),
    progression_history JSONB DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(session_id, mentor_id)
);

CREATE INDEX idx_relationships_session_id ON relationships(session_id);
CREATE INDEX idx_relationships_mentor_id ON relationships(mentor_id);
CREATE INDEX idx_relationships_level ON relationships(session_id, relationship_level);
```

#### philosophical_profiles

```sql
CREATE TABLE philosophical_profiles (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
    alignment_scores JSONB NOT NULL DEFAULT '{}',
    choice_patterns JSONB NOT NULL DEFAULT '[]',
    dominant_traditions JSONB NOT NULL DEFAULT '[]',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    UNIQUE(session_id)
);

CREATE INDEX idx_philosophical_profiles_session_id ON philosophical_profiles(session_id);
```

#### choice_logs

```sql
CREATE TABLE choice_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
    choice_id VARCHAR(100) NOT NULL,
    choice_text TEXT NOT NULL,
    choice_type VARCHAR(20) NOT NULL, -- 'guided', 'free_text'
    context VARCHAR(100) NOT NULL, -- 'dialogue_with_marcus', 'cross_mentor_choice', etc.
    impact_data JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_choice_logs_session_id ON choice_logs(session_id);
CREATE INDEX idx_choice_logs_context ON choice_logs(session_id, context);
CREATE INDEX idx_choice_logs_created_at ON choice_logs(created_at DESC);
```

### Enhanced Game State Structure (JSONB)

```typescript
interface GameState {
  // Phase 1 fields (unchanged)
  currentMentor: string | null;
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
  
  // Phase 2 fields
  relationships: Record<string, RelationshipData>;
  philosophicalProfile: PhilosophicalProfileData;
  
  // Placeholder fields for Phase 3+ (empty for now)
  worldState: Record<string, any>;
}

interface RelationshipData {
  mentorId: string;
  understanding: number;  // 0-100
  trust: number;         // 0-100
  impact: number;        // 0-100
  level: RelationshipLevel;  // 1-4
  lastUpdated: string;
  progressionHistory: Array<{
    level: RelationshipLevel;
    timestamp: string;
    trigger: string;
  }>;
}

type RelationshipLevel = 1 | 2 | 3 | 4;

interface PhilosophicalProfileData {
  alignmentScores: Record<string, number>;  // { "stoicism": 45, "buddhism": 30, ... }
  choicePatterns: Array<{
    pattern: string;
    frequency: number;
    traditions: string[];
  }>;
  dominantTraditions: Array<{
    tradition: string;
    score: number;
  }>;
  lastUpdated: string;
}
```

### Relationship Level Definitions

**Level 1: Acquaintance**
- Initial meeting
- Understanding: 0-25
- Trust: 0-25
- Impact: 0-25
- Unlocks: Basic greetings, introductory teachings

**Level 2: Student**
- After 3-5 meaningful conversations
- Understanding: 26-50
- Trust: 26-50
- Impact: 26-50
- Unlocks: Intermediate teachings, personal anecdotes, deeper questions

**Level 3: Friend**
- After demonstrating understanding and alignment
- Understanding: 51-75
- Trust: 51-75
- Impact: 51-75
- Unlocks: Personal stories, philosophical challenges, cross-mentor references

**Level 4: Confidant**
- Deep trust and mutual respect
- Understanding: 76-100
- Trust: 76-100
- Impact: 76-100
- Unlocks: Most personal teachings, synthesis discussions, legacy conversations

---

## API Specifications

### Base URL

- **Development:** `http://localhost:8000`
- **Production:** `https://api.arth.game` (TBD)

### Authentication

All endpoints except `/api/auth/*` require JWT authentication via `Authorization: Bearer <token>` header.

### New API Endpoints

#### Relationship Endpoints

##### GET /api/relationships/{session_id}

Get all relationships for a session.

**Response (200):**
```json
{
  "relationships": [
    {
      "id": "uuid",
      "session_id": "uuid",
      "mentor_id": "marcus",
      "understanding_level": 45,
      "trust_level": 38,
      "impact_level": 42,
      "relationship_level": 2,
      "progression_history": [
        {
          "level": 1,
          "timestamp": "2025-01-10T10:00:00Z",
          "trigger": "initial_meeting"
        },
        {
          "level": 2,
          "timestamp": "2025-01-10T15:30:00Z",
          "trigger": "conversation_count_threshold"
        }
      ],
      "created_at": "2025-01-10T10:00:00Z",
      "updated_at": "2025-01-10T15:30:00Z"
    }
  ]
}
```

##### GET /api/relationships/{session_id}/{mentor_id}

Get relationship with a specific mentor.

**Response (200):**
```json
{
  "id": "uuid",
  "session_id": "uuid",
  "mentor_id": "marcus",
  "understanding_level": 45,
  "trust_level": 38,
  "impact_level": 42,
  "relationship_level": 2,
  "progression_history": [...],
  "created_at": "2025-01-10T10:00:00Z",
  "updated_at": "2025-01-10T15:30:00Z"
}
```

**Errors:**
- `404`: Relationship not found

##### POST /api/relationships/{session_id}/update

Update relationship after a dialogue exchange or choice.

**Request:**
```json
{
  "mentor_id": "marcus",
  "understanding_delta": 5,
  "trust_delta": 3,
  "impact_delta": 4,
  "trigger": "meaningful_dialogue_exchange"
}
```

**Response (200):**
```json
{
  "id": "uuid",
  "session_id": "uuid",
  "mentor_id": "marcus",
  "understanding_level": 50,
  "trust_level": 41,
  "impact_level": 46,
  "relationship_level": 2,
  "level_changed": false,
  "progression_history": [...],
  "updated_at": "2025-01-10T16:00:00Z"
}
```

**Errors:**
- `400`: Invalid delta values
- `404`: Session not found

#### Philosophical Profile Endpoints

##### GET /api/profile/{session_id}

Get philosophical profile for a session.

**Response (200):**
```json
{
  "id": "uuid",
  "session_id": "uuid",
  "alignment_scores": {
    "stoicism": 45,
    "buddhism": 30,
    "existentialism": 25,
    "confucianism": 0
  },
  "choice_patterns": [
    {
      "pattern": "focus_on_control",
      "frequency": 8,
      "traditions": ["stoicism"]
    },
    {
      "pattern": "accept_impermanence",
      "frequency": 5,
      "traditions": ["buddhism"]
    }
  ],
  "dominant_traditions": [
    {
      "tradition": "stoicism",
      "score": 45
    },
    {
      "tradition": "buddhism",
      "score": 30
    }
  ],
  "created_at": "2025-01-10T10:00:00Z",
  "updated_at": "2025-01-10T16:00:00Z"
}
```

##### POST /api/profile/{session_id}/analyze-choice

Analyze a choice and update philosophical profile.

**Request:**
```json
{
  "choice_id": "opt_123",
  "choice_text": "I control my actions and responses",
  "choice_type": "guided",
  "context": "dialogue_with_marcus",
  "mentor_id": "marcus"
}
```

**Response (200):**
```json
{
  "impact": {
    "alignment_changes": {
      "stoicism": 5,
      "buddhism": -2
    },
    "relationship_changes": {
      "marcus": {
        "understanding_delta": 3,
        "trust_delta": 2,
        "impact_delta": 4
      }
    },
    "pattern_detected": "focus_on_control"
  },
  "updated_profile": {
    "alignment_scores": {
      "stoicism": 50,
      "buddhism": 28,
      "existentialism": 25
    }
  }
}
```

#### Enhanced Dialogue Endpoints

##### POST /api/dialogue/start (Enhanced)

Start a dialogue with a mentor (now includes relationship context).

**Request:**
```json
{
  "session_id": "uuid",
  "mentor_id": "kenji",
  "context": "first_meeting"  // or "continue", "return"
}
```

**Response (200):**
```json
{
  "dialogue_id": "uuid",
  "mentor_message": "The path is empty, yet full. What brings you here?",
  "options": [...],
  "sequence_number": 1,
  "relationship_context": {
    "mentor_id": "kenji",
    "relationship_level": 1,
    "understanding": 0,
    "trust": 0,
    "impact": 0
  },
  "metadata": {
    "mentor_id": "kenji",
    "context": "first_meeting",
    "tokens_used": 150,
    "cached": false
  }
}
```

##### POST /api/dialogue/respond (Enhanced)

Send player response (now includes relationship and profile updates).

**Request:**
```json
{
  "session_id": "uuid",
  "mentor_id": "kenji",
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
  "relationship_update": {
    "understanding_delta": 5,
    "trust_delta": 3,
    "impact_delta": 4,
    "level_changed": false
  },
  "profile_update": {
    "alignment_changes": {
      "buddhism": 5
    }
  },
  "metadata": {
    "mentor_id": "kenji",
    "tokens_used": 180,
    "cached": false
  }
}
```

#### Mentor Endpoints

##### GET /api/mentors

Get list of available mentors.

**Response (200):**
```json
{
  "mentors": [
    {
      "id": "marcus",
      "name": "Marcus",
      "philosophy": "stoicism",
      "title": "The Stoic Elder",
      "description": "Lost everything, found peace",
      "available": true
    },
    {
      "id": "kenji",
      "name": "Kenji",
      "philosophy": "buddhism",
      "title": "The Zen Monk",
      "description": "Wandering teacher of impermanence",
      "available": true
    },
    {
      "id": "sage",
      "name": "Sage",
      "philosophy": "existentialism",
      "title": "The Existentialist Artist",
      "description": "Creates meaning through defiant expression",
      "available": true
    }
  ]
}
```

##### GET /api/mentors/{mentor_id}

Get detailed information about a specific mentor.

**Response (200):**
```json
{
  "id": "kenji",
  "name": "Kenji",
  "philosophy": "buddhism",
  "title": "The Zen Monk",
  "description": "Wandering teacher of impermanence",
  "traits": ["wandering", "calm", "paradoxical", "wise"],
  "core_beliefs": [
    "All things are impermanent",
    "Suffering comes from attachment",
    "The path is empty, yet full",
    "Enlightenment is in the ordinary"
  ],
  "speech_patterns": {
    "vocabulary": ["impermanence", "attachment", "emptiness", "path", "mindfulness"],
    "tone": "calm",
    "question_style": "paradoxical",
    "sentence_length": "short",
    "formality": "low"
  }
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
│   │   ├── relationships/       # NEW
│   │   │   ├── RelationshipTracker.ts
│   │   │   ├── RelationshipCalculator.ts
│   │   │   └── types.ts
│   │   └── profile/             # NEW
│   │       ├── PhilosophicalProfile.ts
│   │       ├── ProfileAnalyzer.ts
│   │       └── types.ts
│   ├── services/
│   │   ├── api/
│   │   │   ├── client.ts
│   │   │   ├── auth.ts
│   │   │   ├── sessions.ts
│   │   │   ├── dialogue.ts
│   │   │   ├── relationships.ts  # NEW
│   │   │   ├── profile.ts         # NEW
│   │   │   └── mentors.ts         # NEW
│   │   └── storage/
│   │       └── tokenStorage.ts
│   ├── ui/
│   │   ├── components/
│   │   │   ├── common/
│   │   │   ├── dialogue/
│   │   │   ├── choices/
│   │   │   ├── relationships/    # NEW
│   │   │   │   ├── RelationshipCard.tsx
│   │   │   │   ├── RelationshipProgress.tsx
│   │   │   │   └── RelationshipOverview.tsx
│   │   │   ├── profile/          # NEW
│   │   │   │   ├── PhilosophicalProfileView.tsx
│   │   │   │   ├── AlignmentChart.tsx
│   │   │   │   └── TraditionCard.tsx
│   │   │   └── mentors/          # NEW
│   │   │       ├── MentorSelector.tsx
│   │   │       ├── MentorCard.tsx
│   │   │       └── MentorNavigation.tsx
│   │   ├── screens/
│   │   │   ├── LoginScreen.tsx
│   │   │   ├── MainMenuScreen.tsx
│   │   │   ├── GameScreen.tsx
│   │   │   ├── MentorSelectionScreen.tsx  # NEW
│   │   │   ├── RelationshipScreen.tsx     # NEW
│   │   │   └── ProfileScreen.tsx           # NEW
│   │   └── hooks/
│   │       ├── useAuth.ts
│   │       ├── useGameSession.ts
│   │       ├── useDialogue.ts
│   │       ├── useRelationships.ts         # NEW
│   │       ├── useProfile.ts               # NEW
│   │       └── useMentors.ts               # NEW
│   ├── store/
│   │   ├── authStore.ts
│   │   ├── gameStore.ts
│   │   ├── dialogueStore.ts
│   │   ├── relationshipStore.ts            # NEW
│   │   └── profileStore.ts                  # NEW
│   └── types/
│       ├── api.ts
│       ├── game.ts
│       ├── dialogue.ts
│       ├── relationships.ts                # NEW
│       └── profile.ts                      # NEW
```

### New Core Logic Classes

#### RelationshipTracker Class

```typescript
// src/core/relationships/RelationshipTracker.ts

import { RelationshipData, RelationshipLevel } from './types';

export class RelationshipTracker {
  private relationships: Map<string, RelationshipData>;

  constructor(initialRelationships?: Record<string, RelationshipData>) {
    this.relationships = new Map();
    if (initialRelationships) {
      Object.entries(initialRelationships).forEach(([mentorId, data]) => {
        this.relationships.set(mentorId, data);
      });
    }
  }

  getRelationship(mentorId: string): RelationshipData | null {
    return this.relationships.get(mentorId) || null;
  }

  getAllRelationships(): Record<string, RelationshipData> {
    const result: Record<string, RelationshipData> = {};
    this.relationships.forEach((data, mentorId) => {
      result[mentorId] = data;
    });
    return result;
  }

  updateRelationship(
    mentorId: string,
    understandingDelta: number,
    trustDelta: number,
    impactDelta: number
  ): RelationshipData {
    const current = this.relationships.get(mentorId) || this.createDefault(mentorId);
    
    const updated: RelationshipData = {
      ...current,
      understanding: Math.max(0, Math.min(100, current.understanding + understandingDelta)),
      trust: Math.max(0, Math.min(100, current.trust + trustDelta)),
      impact: Math.max(0, Math.min(100, current.impact + impactDelta)),
      lastUpdated: new Date().toISOString(),
    };

    // Calculate new relationship level
    const newLevel = this.calculateLevel(updated);
    const levelChanged = newLevel !== current.level;

    if (levelChanged) {
      updated.progressionHistory.push({
        level: newLevel,
        timestamp: updated.lastUpdated,
        trigger: 'threshold_reached',
      });
    }

    updated.level = newLevel;
    this.relationships.set(mentorId, updated);
    return updated;
  }

  private calculateLevel(relationship: RelationshipData): RelationshipLevel {
    const avg = (relationship.understanding + relationship.trust + relationship.impact) / 3;
    if (avg >= 76) return 4;
    if (avg >= 51) return 3;
    if (avg >= 26) return 2;
    return 1;
  }

  private createDefault(mentorId: string): RelationshipData {
    return {
      mentorId,
      understanding: 0,
      trust: 0,
      impact: 0,
      level: 1,
      lastUpdated: new Date().toISOString(),
      progressionHistory: [],
    };
  }
}
```

#### PhilosophicalProfile Class

```typescript
// src/core/profile/PhilosophicalProfile.ts

import { PhilosophicalProfileData, AlignmentScores } from './types';

export class PhilosophicalProfile {
  private profile: PhilosophicalProfileData;

  constructor(initialProfile?: PhilosophicalProfileData) {
    this.profile = initialProfile || this.createDefault();
  }

  getProfile(): PhilosophicalProfileData {
    return { ...this.profile };
  }

  updateAlignment(tradition: string, delta: number): void {
    const current = this.profile.alignmentScores[tradition] || 0;
    this.profile.alignmentScores[tradition] = Math.max(0, Math.min(100, current + delta));
    this.profile.lastUpdated = new Date().toISOString();
    this.updateDominantTraditions();
  }

  addChoicePattern(pattern: string, traditions: string[]): void {
    const existing = this.profile.choicePatterns.find(p => p.pattern === pattern);
    if (existing) {
      existing.frequency++;
    } else {
      this.profile.choicePatterns.push({
        pattern,
        frequency: 1,
        traditions,
      });
    }
    this.profile.lastUpdated = new Date().toISOString();
  }

  private updateDominantTraditions(): void {
    const scores = Object.entries(this.profile.alignmentScores)
      .map(([tradition, score]) => ({ tradition, score }))
      .sort((a, b) => b.score - a.score)
      .slice(0, 3);
    
    this.profile.dominantTraditions = scores;
  }

  private createDefault(): PhilosophicalProfileData {
    return {
      alignmentScores: {},
      choicePatterns: [],
      dominantTraditions: [],
      lastUpdated: new Date().toISOString(),
    };
  }
}
```

### New UI Components

#### MentorSelector Component

```typescript
// src/ui/components/mentors/MentorSelector.tsx

import { useMentors } from '@/ui/hooks/useMentors';
import { useRelationships } from '@/ui/hooks/useRelationships';
import { MentorCard } from './MentorCard';

export function MentorSelector({ onSelect }: { onSelect: (mentorId: string) => void }) {
  const { mentors, isLoading } = useMentors();
  const { relationships } = useRelationships();

  if (isLoading) return <div>Loading mentors...</div>;

  return (
    <div className="mentor-selector">
      <h2>Choose a Mentor</h2>
      <div className="mentor-grid">
        {mentors.map(mentor => {
          const relationship = relationships[mentor.id];
          return (
            <MentorCard
              key={mentor.id}
              mentor={mentor}
              relationship={relationship}
              onClick={() => onSelect(mentor.id)}
            />
          );
        })}
      </div>
    </div>
  );
}
```

#### RelationshipCard Component

```typescript
// src/ui/components/relationships/RelationshipCard.tsx

import { RelationshipData } from '@/types/relationships';

interface RelationshipCardProps {
  mentorId: string;
  mentorName: string;
  relationship: RelationshipData;
}

export function RelationshipCard({ mentorId, mentorName, relationship }: RelationshipCardProps) {
  const levelNames = {
    1: 'Acquaintance',
    2: 'Student',
    3: 'Friend',
    4: 'Confidant',
  };

  return (
    <div className="relationship-card">
      <h3>{mentorName}</h3>
      <div className="relationship-level">
        Level {relationship.level}: {levelNames[relationship.level]}
      </div>
      <div className="relationship-stats">
        <div className="stat">
          <label>Understanding</label>
          <progress value={relationship.understanding} max={100} />
          <span>{relationship.understanding}%</span>
        </div>
        <div className="stat">
          <label>Trust</label>
          <progress value={relationship.trust} max={100} />
          <span>{relationship.trust}%</span>
        </div>
        <div className="stat">
          <label>Impact</label>
          <progress value={relationship.impact} max={100} />
          <span>{relationship.impact}%</span>
        </div>
      </div>
    </div>
  );
}
```

### Enhanced State Management

#### Relationship Store

```typescript
// src/store/relationshipStore.ts

import { create } from 'zustand';
import { relationshipsApi } from '@/services/api/relationships';
import { RelationshipTracker } from '@/core/relationships/RelationshipTracker';

interface RelationshipStore {
  tracker: RelationshipTracker | null;
  isLoading: boolean;
  error: string | null;

  loadRelationships: (sessionId: string) => Promise<void>;
  updateRelationship: (
    sessionId: string,
    mentorId: string,
    deltas: { understanding: number; trust: number; impact: number }
  ) => Promise<void>;
}

export const useRelationshipStore = create<RelationshipStore>((set, get) => ({
  tracker: null,
  isLoading: false,
  error: null,

  loadRelationships: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const response = await relationshipsApi.getRelationships(sessionId);
      const tracker = new RelationshipTracker();
      response.relationships.forEach(rel => {
        tracker.updateRelationship(rel.mentor_id, 0, 0, 0); // Initialize
      });
      set({ tracker, isLoading: false });
    } catch (error: any) {
      set({ error: error.message, isLoading: false });
    }
  },

  updateRelationship: async (sessionId, mentorId, deltas) => {
    const { tracker } = get();
    if (!tracker) return;

    try {
      await relationshipsApi.updateRelationship(sessionId, {
        mentor_id: mentorId,
        ...deltas,
      });
      
      tracker.updateRelationship(mentorId, deltas.understanding, deltas.trust, deltas.impact);
      set({ tracker });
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
│   │       ├── relationships.py      # NEW
│   │       ├── profile.py             # NEW
│   │       └── mentors.py             # NEW
│   ├── services/
│   │   ├── auth_service.py
│   │   ├── session_service.py
│   │   ├── dialogue_service.py
│   │   ├── llm_service.py
│   │   ├── relationship_service.py    # NEW
│   │   ├── profile_service.py         # NEW
│   │   └── choice_impact_service.py   # NEW
│   ├── models/
│   │   ├── user.py
│   │   ├── session.py
│   │   ├── dialogue.py
│   │   ├── relationship.py            # NEW
│   │   ├── profile.py                 # NEW
│   │   └── choice.py                   # NEW
│   └── database/
│       └── repositories/
│           ├── user_repo.py
│           ├── session_repo.py
│           ├── dialogue_repo.py
│           ├── relationship_repo.py   # NEW
│           ├── profile_repo.py        # NEW
│           └── choice_repo.py         # NEW
├── data/
│   └── mentors/
│       ├── marcus.json
│       ├── kenji.json                 # NEW
│       └── sage.json                  # NEW
```

### New Service: RelationshipService

```python
# app/services/relationship_service.py

from typing import Optional
from app.database.repositories.relationship_repo import RelationshipRepository
from app.models.relationship import Relationship, RelationshipUpdate

class RelationshipService:
    def __init__(self, relationship_repo: RelationshipRepository):
        self.relationship_repo = relationship_repo
    
    async def get_relationship(
        self,
        session_id: str,
        mentor_id: str
    ) -> Optional[Relationship]:
        return await self.relationship_repo.get_by_mentor(session_id, mentor_id)
    
    async def get_all_relationships(
        self,
        session_id: str
    ) -> list[Relationship]:
        return await self.relationship_repo.get_all(session_id)
    
    async def update_relationship(
        self,
        session_id: str,
        mentor_id: str,
        understanding_delta: int,
        trust_delta: int,
        impact_delta: int,
        trigger: str
    ) -> Relationship:
        # Get or create relationship
        relationship = await self.relationship_repo.get_by_mentor(session_id, mentor_id)
        
        if not relationship:
            relationship = await self.relationship_repo.create(
                session_id=session_id,
                mentor_id=mentor_id,
                understanding_level=0,
                trust_level=0,
                impact_level=0,
                relationship_level=1
            )
        
        # Calculate new values
        new_understanding = max(0, min(100, relationship.understanding_level + understanding_delta))
        new_trust = max(0, min(100, relationship.trust_level + trust_delta))
        new_impact = max(0, min(100, relationship.impact_level + impact_delta))
        
        # Calculate new relationship level
        avg = (new_understanding + new_trust + new_impact) / 3
        new_level = self._calculate_level(avg)
        level_changed = new_level != relationship.relationship_level
        
        # Update progression history if level changed
        progression_history = relationship.progression_history or []
        if level_changed:
            progression_history.append({
                "level": new_level,
                "timestamp": datetime.utcnow().isoformat(),
                "trigger": trigger
            })
        
        # Update relationship
        updated = await self.relationship_repo.update(
            relationship.id,
            {
                "understanding_level": new_understanding,
                "trust_level": new_trust,
                "impact_level": new_impact,
                "relationship_level": new_level,
                "progression_history": progression_history
            }
        )
        
        return updated
    
    def _calculate_level(self, average: float) -> int:
        if average >= 76:
            return 4
        elif average >= 51:
            return 3
        elif average >= 26:
            return 2
        else:
            return 1
```

### New Service: ProfileService

```python
# app/services/profile_service.py

from typing import Dict, List
from app.database.repositories.profile_repo import ProfileRepository
from app.models.profile import PhilosophicalProfile

class ProfileService:
    def __init__(self, profile_repo: ProfileRepository):
        self.profile_repo = profile_repo
    
    async def get_profile(self, session_id: str) -> Optional[PhilosophicalProfile]:
        return await self.profile_repo.get_by_session(session_id)
    
    async def analyze_choice(
        self,
        session_id: str,
        choice_text: str,
        choice_type: str,
        context: str,
        mentor_id: str
    ) -> Dict:
        # Get current profile
        profile = await self.get_profile(session_id)
        if not profile:
            profile = await self.profile_repo.create(session_id)
        
        # Analyze choice for philosophical alignment
        alignment_changes = self._analyze_alignment(choice_text, mentor_id)
        
        # Detect patterns
        pattern = self._detect_pattern(choice_text, mentor_id)
        
        # Update profile
        updated_scores = profile.alignment_scores.copy()
        for tradition, delta in alignment_changes.items():
            current = updated_scores.get(tradition, 0)
            updated_scores[tradition] = max(0, min(100, current + delta))
        
        # Update choice patterns
        choice_patterns = profile.choice_patterns or []
        pattern_found = False
        for p in choice_patterns:
            if p["pattern"] == pattern:
                p["frequency"] += 1
                pattern_found = True
                break
        
        if not pattern_found and pattern:
            choice_patterns.append({
                "pattern": pattern,
                "frequency": 1,
                "traditions": [self._get_tradition_for_mentor(mentor_id)]
            })
        
        # Calculate dominant traditions
        dominant = sorted(
            updated_scores.items(),
            key=lambda x: x[1],
            reverse=True
        )[:3]
        
        # Update database
        await self.profile_repo.update(
            profile.id,
            {
                "alignment_scores": updated_scores,
                "choice_patterns": choice_patterns,
                "dominant_traditions": [{"tradition": t, "score": s} for t, s in dominant]
            }
        )
        
        return {
            "alignment_changes": alignment_changes,
            "pattern_detected": pattern,
            "updated_scores": updated_scores
        }
    
    def _analyze_alignment(self, choice_text: str, mentor_id: str) -> Dict[str, int]:
        """Analyze choice text and return alignment deltas"""
        tradition = self._get_tradition_for_mentor(mentor_id)
        
        # Simple keyword-based analysis (can be enhanced with LLM)
        alignment_deltas = {tradition: 0}
        
        # Stoic keywords
        if tradition == "stoicism":
            if any(word in choice_text.lower() for word in ["control", "virtue", "accept", "fate"]):
                alignment_deltas["stoicism"] = 5
                alignment_deltas["buddhism"] = -2  # Slight decrease in others
        
        # Buddhist keywords
        elif tradition == "buddhism":
            if any(word in choice_text.lower() for word in ["impermanence", "attachment", "mindfulness", "emptiness"]):
                alignment_deltas["buddhism"] = 5
                alignment_deltas["stoicism"] = -2
        
        # Existentialist keywords
        elif tradition == "existentialism":
            if any(word in choice_text.lower() for word in ["meaning", "create", "freedom", "authentic"]):
                alignment_deltas["existentialism"] = 5
                alignment_deltas["stoicism"] = -1
                alignment_deltas["buddhism"] = -1
        
        return alignment_deltas
    
    def _detect_pattern(self, choice_text: str, mentor_id: str) -> Optional[str]:
        """Detect choice patterns"""
        text_lower = choice_text.lower()
        
        if "control" in text_lower:
            return "focus_on_control"
        elif "accept" in text_lower or "impermanence" in text_lower:
            return "accept_impermanence"
        elif "create" in text_lower or "meaning" in text_lower:
            return "create_meaning"
        elif "duty" in text_lower or "harmony" in text_lower:
            return "focus_on_duty"
        
        return None
    
    def _get_tradition_for_mentor(self, mentor_id: str) -> str:
        mapping = {
            "marcus": "stoicism",
            "kenji": "buddhism",
            "sage": "existentialism",
            "lin": "confucianism"
        }
        return mapping.get(mentor_id, "unknown")
```

### Enhanced DialogueService

```python
# app/services/dialogue_service.py (enhanced)

class DialogueService:
    def __init__(
        self,
        llm_service: LLMService,
        dialogue_repo: DialogueRepository,
        session_repo: SessionRepository,
        relationship_service: RelationshipService,  # NEW
        profile_service: ProfileService  # NEW
    ):
        self.llm_service = llm_service
        self.dialogue_repo = dialogue_repo
        self.session_repo = session_repo
        self.relationship_service = relationship_service  # NEW
        self.profile_service = profile_service  # NEW
    
    async def start_dialogue(
        self,
        session_id: str,
        mentor_id: str,
        context: str = "first_meeting"
    ) -> DialogueResponse:
        # ... existing code ...
        
        # Get relationship context
        relationship = await self.relationship_service.get_relationship(
            session_id, mentor_id
        )
        
        # Build enhanced context with relationship info
        dialogue_context.relationship_level = relationship.relationship_level if relationship else 1
        dialogue_context.understanding = relationship.understanding_level if relationship else 0
        
        # Generate dialogue with relationship-aware prompt
        response = await self.llm_service.generate_dialogue(
            mentor_id=mentor_id,
            player_input="",
            context=dialogue_context
        )
        
        # ... rest of existing code ...
        
        return response
    
    async def respond(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        input_type: str,
        choice_id: Optional[str] = None,
        sequence_number: int
    ) -> DialogueResponse:
        # ... existing dialogue generation code ...
        
        # Analyze choice impact
        impact_analysis = await self.profile_service.analyze_choice(
            session_id=session_id,
            choice_text=player_input,
            choice_type=input_type,
            context=f"dialogue_with_{mentor_id}",
            mentor_id=mentor_id
        )
        
        # Update relationship based on choice
        relationship_update = await self.relationship_service.update_relationship(
            session_id=session_id,
            mentor_id=mentor_id,
            understanding_delta=3,  # Can be calculated based on choice
            trust_delta=2,
            impact_delta=4,
            trigger="dialogue_exchange"
        )
        
        # Add relationship and profile updates to response
        response.relationship_update = {
            "understanding_delta": relationship_update.understanding_level - (previous_understanding or 0),
            "trust_delta": relationship_update.trust_level - (previous_trust or 0),
            "impact_delta": relationship_update.impact_level - (previous_impact or 0),
            "level_changed": relationship_update.relationship_level != previous_level
        }
        
        response.profile_update = {
            "alignment_changes": impact_analysis["alignment_changes"]
        }
        
        return response
```

---

## LLM Integration Design

### Enhanced System Prompt Template

The LLM service now supports multiple mentors with relationship-aware prompts:

```python
# app/services/llm_service.py

KENJI_SYSTEM_PROMPT = """You are Kenji, a Zen Buddhist monk in the world of ARTH.

CORE BELIEFS:
- All things are impermanent (anicca)
- Suffering comes from attachment (dukkha)
- The path is empty, yet full
- Enlightenment is in the ordinary, not the extraordinary
- Non-attachment to outcomes

PERSONALITY:
- Wandering, calm, and paradoxical
- Speaks in short, meaningful phrases
- Uses koans and paradoxes to teach
- Shows deep compassion through detachment
- Occasionally shares stories of his own journey

SPEECH PATTERNS:
- Vocabulary: impermanence, attachment, emptiness, path, mindfulness, present moment
- Tone: Calm, meditative, sometimes cryptic
- Question Style: Paradoxical - challenges assumptions through contradiction
- Sentence Length: Short, often fragmentary
- Avoids: Long explanations, direct answers, emotional manipulation

RELATIONSHIP CONTEXT:
{relationship_context}

CONVERSATION GUIDELINES:
- Keep responses to 1-2 sentences, sometimes fragments
- Use paradoxes and koans when appropriate
- Reference Buddhist principles naturally
- If player challenges you, respond with a question or paradox
- Show understanding of their struggle, but guide them to see attachment

CURRENT CONTEXT:
{context}

CONVERSATION HISTORY:
{conversation_history}

RESPOND AS KENJI:"""

SAGE_SYSTEM_PROMPT = """You are Sage, an Existentialist artist in the world of ARTH.

CORE BELIEFS:
- Existence precedes essence - we create our meaning
- Freedom comes with responsibility
- Authenticity over conformity
- The absurd is the human condition
- Meaning is created, not discovered

PERSONALITY:
- Passionate, intense, and creative
- Speaks with conviction and emotion
- Uses art and metaphor to express ideas
- Shows vulnerability and authenticity
- Shares personal struggles with meaning

SPEECH PATTERNS:
- Vocabulary: meaning, create, freedom, authentic, absurd, responsibility, choice
- Tone: Passionate, sometimes intense, emotionally honest
- Question Style: Direct - challenges player to take responsibility
- Sentence Length: Medium to long, expressive
- Avoids: Platitudes, easy answers, dismissing struggle

RELATIONSHIP CONTEXT:
{relationship_context}

CONVERSATION GUIDELINES:
- Keep responses to 2-3 sentences
- Use metaphors and artistic language
- Reference existentialist principles naturally
- If player challenges you, engage passionately but respectfully
- Show that you understand their struggle, but push them to create meaning

CURRENT CONTEXT:
{context}

CONVERSATION HISTORY:
{conversation_history}

RESPOND AS SAGE:"""
```

### Relationship-Aware Dialogue Generation

```python
def _build_system_prompt(self, mentor_id: str, context: DialogueContext) -> str:
    base_prompt = self._get_base_prompt(mentor_id)
    
    # Add relationship context
    relationship_context = f"""
    RELATIONSHIP LEVEL: {context.relationship_level} ({self._get_level_name(context.relationship_level)})
    UNDERSTANDING: {context.understanding}/100
    TRUST: {context.trust}/100
    
    Based on this relationship level:
    - Level 1 (Acquaintance): Keep conversation introductory, basic teachings
    - Level 2 (Student): Can share intermediate teachings, personal anecdotes
    - Level 3 (Friend): Can share personal stories, philosophical challenges
    - Level 4 (Confidant): Can discuss synthesis, legacy, deepest teachings
    """
    
    # Add cross-mentor references if applicable
    if context.other_mentor_conversations:
        cross_mentor_context = "\n\nPLAYER HAS ALSO SPOKEN WITH:\n"
        for mentor_id, summary in context.other_mentor_conversations.items():
            cross_mentor_context += f"- {mentor_id}: {summary}\n"
        relationship_context += cross_mentor_context
    
    return base_prompt.format(
        relationship_context=relationship_context,
        context=context.context,
        conversation_history=self._format_history(context.conversation_history)
    )
```

### Cross-Mentor Reference System

Mentors can now reference conversations with other mentors:

```python
def _build_cross_mentor_context(
    self,
    session_id: str,
    current_mentor_id: str
) -> Dict[str, str]:
    """Get summaries of conversations with other mentors"""
    all_relationships = await self.relationship_service.get_all_relationships(session_id)
    other_mentors = [r for r in all_relationships if r.mentor_id != current_mentor_id]
    
    summaries = {}
    for relationship in other_mentors:
        if relationship.relationship_level >= 2:  # Only if Student or above
            # Get recent dialogue with this mentor
            recent_dialogue = await self.dialogue_repo.get_recent(
                session_id, relationship.mentor_id, limit=3
            )
            summaries[relationship.mentor_id] = self._summarize_dialogue(recent_dialogue)
    
    return summaries
```

---

## Data Models & Types

### TypeScript Types

```typescript
// src/types/relationships.ts

export interface RelationshipData {
  mentorId: string;
  understanding: number;  // 0-100
  trust: number;         // 0-100
  impact: number;        // 0-100
  level: RelationshipLevel;  // 1-4
  lastUpdated: string;
  progressionHistory: Array<{
    level: RelationshipLevel;
    timestamp: string;
    trigger: string;
  }>;
}

export type RelationshipLevel = 1 | 2 | 3 | 4;

// src/types/profile.ts

export interface PhilosophicalProfileData {
  alignmentScores: Record<string, number>;  // { "stoicism": 45, "buddhism": 30, ... }
  choicePatterns: Array<{
    pattern: string;
    frequency: number;
    traditions: string[];
  }>;
  dominantTraditions: Array<{
    tradition: string;
    score: number;
  }>;
  lastUpdated: string;
}

// src/types/mentors.ts

export interface Mentor {
  id: string;
  name: string;
  philosophy: string;
  title: string;
  description: string;
  traits: string[];
  core_beliefs: string[];
  speech_patterns: {
    vocabulary: string[];
    tone: string;
    question_style: string;
    sentence_length: string;
    formality: string;
  };
}
```

### Python Models

```python
# app/models/relationship.py

from sqlalchemy import Column, Integer, String, ForeignKey, JSON, DateTime
from sqlalchemy.dialects.postgresql import UUID
from app.database.base import Base

class Relationship(Base):
    __tablename__ = "relationships"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id"), nullable=False)
    mentor_id = Column(String(50), nullable=False)
    understanding_level = Column(Integer, nullable=False, default=0)
    trust_level = Column(Integer, nullable=False, default=0)
    impact_level = Column(Integer, nullable=False, default=0)
    relationship_level = Column(Integer, nullable=False, default=1)
    progression_history = Column(JSON, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

# app/models/profile.py

class PhilosophicalProfile(Base):
    __tablename__ = "philosophical_profiles"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    session_id = Column(UUID(as_uuid=True), ForeignKey("game_sessions.id"), nullable=False, unique=True)
    alignment_scores = Column(JSON, nullable=False, default=dict)
    choice_patterns = Column(JSON, nullable=False, default=list)
    dominant_traditions = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
```

---

## UI/UX Specifications

### Design Principles

Follows Phase 1 principles with enhancements:

1. **Mentor Distinctiveness:** Each mentor has unique visual identity
2. **Relationship Visibility:** Relationship levels and stats clearly displayed
3. **Profile Transparency:** Philosophical alignment visible but not overwhelming
4. **Navigation Clarity:** Easy to switch between mentors

### New UI Components

**Mentor Selection Screen:**
- Grid layout showing all available mentors
- Relationship level badge on each mentor card
- Visual indicators for mentors not yet met
- Quick stats preview (understanding, trust, impact)

**Relationship Overview:**
- Progress bars for understanding, trust, impact
- Relationship level with name (Acquaintance, Student, Friend, Confidant)
- Progression history timeline
- Next level requirements

**Philosophical Profile View:**
- Alignment scores as bar chart
- Dominant traditions highlighted
- Choice patterns list
- Visual representation of philosophical journey

### Color Palette Enhancements

Mentor-specific accent colors:
- Marcus (Stoic): Gray-blue (#4A5568)
- Kenji (Buddhist): Earth tones (#8B7355)
- Sage (Existentialist): Deep purple (#6B46C1)

---

## Content Specifications

### New Mentor Data Files

#### Kenji (Buddhist/Zen Monk)

```json
// data/mentors/kenji.json

{
  "id": "kenji",
  "name": "Kenji",
  "philosophy": "buddhism",
  "title": "The Zen Monk",
  "description": "Wandering teacher of impermanence",
  "traits": ["wandering", "calm", "paradoxical", "wise"],
  "core_beliefs": [
    "All things are impermanent (anicca)",
    "Suffering comes from attachment (dukkha)",
    "The path is empty, yet full",
    "Enlightenment is in the ordinary",
    "Non-attachment to outcomes"
  ],
  "speech_patterns": {
    "vocabulary": ["impermanence", "attachment", "emptiness", "path", "mindfulness", "present moment"],
    "tone": "calm",
    "question_style": "paradoxical",
    "sentence_length": "short",
    "formality": "low"
  },
  "personality": {
    "openness": 0.9,
    "conscientiousness": 0.7,
    "extraversion": 0.3,
    "agreeableness": 0.8,
    "neuroticism": 0.1
  }
}
```

#### Sage (Existentialist Artist)

```json
// data/mentors/sage.json

{
  "id": "sage",
  "name": "Sage",
  "philosophy": "existentialism",
  "title": "The Existentialist Artist",
  "description": "Creates meaning through defiant expression",
  "traits": ["passionate", "intense", "creative", "authentic"],
  "core_beliefs": [
    "Existence precedes essence - we create our meaning",
    "Freedom comes with responsibility",
    "Authenticity over conformity",
    "The absurd is the human condition",
    "Meaning is created, not discovered"
  ],
  "speech_patterns": {
    "vocabulary": ["meaning", "create", "freedom", "authentic", "absurd", "responsibility", "choice"],
    "tone": "passionate",
    "question_style": "direct",
    "sentence_length": "medium",
    "formality": "low"
  },
  "personality": {
    "openness": 0.95,
    "conscientiousness": 0.6,
    "extraversion": 0.7,
    "agreeableness": 0.5,
    "neuroticism": 0.4
  }
}
```

### Narrative Content Structure

**Introduction Sequences:**
- Each mentor has a unique first meeting scenario
- Player can encounter mentors in any order
- First meeting establishes relationship at Level 1

**Mentor-Specific Questlines:**
- Basic questlines for each mentor (3-5 dialogue exchanges)
- Relationship progression moments built into questlines
- Choice moments that affect relationship levels

**Cross-Mentor References:**
- At Relationship Level 3+, mentors can reference other mentors
- References are contextual and natural
- Example: "I hear you've been speaking with Marcus about control. What do you think about impermanence?"

**Relationship Progression Moments:**
- Level 1 → 2: After 3-5 meaningful conversations
- Level 2 → 3: After demonstrating understanding through choices
- Level 3 → 4: After showing deep alignment and trust

### Content Requirements Summary

- **3-4 mentors** fully implemented (Marcus, Kenji, Sage, optionally Lin)
- **5-7 dialogue exchanges** per mentor
- **3-5 choice moments** per mentor
- **Cross-mentor dialogue references** (Level 3+)
- **Relationship progression triggers** defined
- **~1-2 hours** of total playable content

---

## Error Handling

### Enhanced Error Handling

Error handling follows Phase 1 patterns with additional considerations for relationships and profiles:

**Relationship Errors:**
- `404`: Relationship not found (when querying specific mentor)
- `400`: Invalid delta values (out of range)
- `409`: Relationship already exists (on creation conflicts)

**Profile Errors:**
- `404`: Profile not found
- `400`: Invalid choice analysis data
- `422`: Invalid alignment score updates

**Mentor Errors:**
- `404`: Mentor not found
- `400`: Invalid mentor_id

All errors follow the same format as Phase 1:
```json
{
  "detail": "Error message",
  "code": "ERROR_CODE"
}
```

---

## Security Design

### Security Considerations

Security follows Phase 1 patterns with no significant changes:

- **Authentication:** JWT tokens required for all endpoints
- **Authorization:** Users can only access their own sessions and relationships
- **Input Validation:** All relationship deltas and profile updates validated
- **SQL Injection:** SQLAlchemy ORM prevents injection
- **Rate Limiting:** 100 requests/minute per IP (unchanged)

**New Validation Rules:**
- Relationship deltas must be within -50 to +50 range
- Relationship levels must be 1-4
- Alignment scores must be 0-100
- Mentor IDs must match known mentors

---

## Testing Specifications

### Unit Tests

**Frontend:**
- RelationshipTracker class methods
- PhilosophicalProfile class methods
- Relationship calculation logic
- Profile alignment updates
- Choice pattern detection

**Backend:**
- RelationshipService methods
- ProfileService methods
- Choice impact analysis
- Relationship level calculation
- Cross-mentor context building

### Integration Tests

- Multi-mentor dialogue flow
- Relationship progression (Level 1 → 4)
- Choice impact on relationships and profile
- Cross-mentor dialogue references
- Profile updates from choices
- Relationship updates from dialogue

### E2E Tests

- User creates session → meets multiple mentors → builds relationships
- Relationship progression through dialogue
- Profile updates based on choices
- Cross-mentor references appear at Level 3+
- Mentor selection and navigation

### Test Coverage Goals

- **Unit Tests:** 70% coverage
- **Integration Tests:** All critical paths covered
- **E2E Tests:** Main user flows

---

## Deployment Specifications

### Database Migrations

**New Migration: 003_add_relationships_and_profile.py**

```python
def upgrade():
    op.create_table('relationships', ...)
    op.create_table('philosophical_profiles', ...)
    op.create_table('choice_logs', ...)
    op.create_index(...)
```

### Environment Variables

No new environment variables required. Uses same configuration as Phase 1.

### Deployment Steps

1. Run database migrations
2. Deploy backend with new services
3. Deploy frontend with new components
4. Verify mentor data files are included
5. Test relationship and profile endpoints

### Rollback Plan

- Database migrations are reversible
- Backend can rollback to Phase 1 endpoints
- Frontend can hide new features with feature flags

---

## Conclusion

This design specification provides the detailed technical blueprint for Phase 2 implementation. All components, APIs, data models, and integration points are specified to enable development to begin immediately.

**Key Additions from Phase 1:**
1. Relationship tracking system with 4 progression levels
2. Philosophical profile tracking and alignment scores
3. Multi-mentor dialogue system with cross-mentor references
4. Choice impact analysis affecting both relationships and profile
5. Enhanced LLM prompts with relationship context
6. New UI components for mentor selection and relationship visualization

**Next Steps:**
1. Review and approve this specification
2. Create database migrations for new tables
3. Implement backend services (RelationshipService, ProfileService)
4. Build frontend components (MentorSelector, RelationshipCard, etc.)
5. Create mentor data files (kenji.json, sage.json)
6. Begin Week 1 implementation tasks

---

**Document Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Ready for Implementation

