# ARTH 1.0 - Technical Architecture Document

**Version:** 1.0  
**Last Updated:** November 2025  
**Status:** Initial Architecture for React Prototype

---

## Table of Contents

1. [Executive Summary](#executive-summary)
2. [System Overview](#system-overview)
3. [Architecture Principles](#architecture-principles)
4. [Component Architecture](#component-architecture)
5. [Data Architecture](#data-architecture)
6. [API Design](#api-design)
7. [LLM Integration](#llm-integration)
8. [Frontend Architecture (React)](#frontend-architecture-react)
9. [Backend Architecture (Python)](#backend-architecture-python)
10. [State Management](#state-management)
11. [Security & Privacy](#security--privacy)
12. [Deployment Architecture](#deployment-architecture)
13. [Migration Path to Unity](#migration-path-to-unity)
14. [Performance Considerations](#performance-considerations)
15. [Development Workflow](#development-workflow)

---

## Executive Summary

ARTH 1.0 is a React-based prototype of a philosophical life simulation game. The architecture is designed to:

- **Validate core gameplay** through a 2D/visual novel interface
- **Enable rapid iteration** on dialogue, choices, and narrative systems
- **Maintain clear migration path** to Unity for 3D exploration
- **Integrate OpenAI LLM** for dynamic, personalized mentor dialogues
- **Separate concerns** between game logic (framework-agnostic) and UI (React-specific)

### Technology Stack

- **Frontend:** React 18+ with TypeScript
- **Backend:** Python 3.11+ (FastAPI)
- **LLM:** OpenAI API (GPT-4/GPT-4 Turbo)
- **Database:** PostgreSQL (game state) + Redis (caching)
- **State Management:** Zustand (frontend) + SQLAlchemy (backend)
- **API Communication:** REST + WebSocket (for real-time dialogue)

---

## System Overview

### High-Level Architecture

```mermaid
graph TB
    subgraph "Client Layer"
        A[React Frontend<br/>TypeScript]
        A1[UI Components]
        A2[Game Logic Core]
        A3[State Management]
        A --> A1
        A --> A2
        A --> A3
    end
    
    subgraph "API Gateway"
        B[FastAPI Backend<br/>Python]
        B1[Authentication]
        B2[Request Routing]
        B --> B1
        B --> B2
    end
    
    subgraph "Service Layer"
        C1[Dialogue Service]
        C2[Game State Service]
        C3[LLM Service]
        C4[Analytics Service]
    end
    
    subgraph "Data Layer"
        D1[(PostgreSQL<br/>Game State)]
        D2[(Redis<br/>Cache)]
        D3[File Storage<br/>Game Content]
    end
    
    subgraph "External Services"
        E1[OpenAI API]
        E2[CDN<br/>Assets]
    end
    
    A -->|HTTP/WebSocket| B
    B --> C1
    B --> C2
    B --> C3
    B --> C4
    
    C1 --> C3
    C2 --> D1
    C3 --> E1
    C3 --> D2
    C4 --> D1
    
    A --> E2
    C2 --> D3
```

### System Boundaries

**Framework-Agnostic Core:**
- Game state management
- Dialogue engine logic
- Choice evaluation
- Relationship tracking
- Philosophy system
- Save/load logic

**React-Specific Layer:**
- UI components
- React hooks
- Component state
- Routing
- Visual rendering

**Backend Services:**
- LLM integration
- Game state persistence
- API endpoints
- Authentication
- Analytics

---

## Architecture Principles

### 1. Separation of Concerns

```
src/
├── core/                    # Framework-agnostic game logic
│   ├── gameState/          # Game state management
│   ├── dialogue/           # Dialogue engine
│   ├── choices/            # Choice system
│   ├── mentors/            # Mentor logic
│   ├── philosophy/         # Philosophy framework
│   ├── relationships/      # Relationship tracking
│   └── world/              # World state
├── services/               # Backend communication
│   ├── api/                # API client
│   ├── llm/                # LLM service wrapper
│   └── websocket/          # WebSocket client
├── ui/                     # React-specific UI
│   ├── components/         # React components
│   ├── screens/            # Screen components
│   ├── hooks/              # Custom React hooks
│   └── styles/             # Styling
├── data/                   # Game content (JSON/YAML)
│   ├── mentors/            # Mentor definitions
│   ├── regions/            # Region data
│   ├── dialogues/          # Dialogue templates
│   └── choices/            # Choice definitions
└── types/                  # TypeScript type definitions
    ├── game.ts
    ├── dialogue.ts
    └── api.ts
```

### 2. Data-Driven Design

All game content stored in JSON/YAML files that both React and Unity can read:

```json
// data/mentors/marcus.json
{
  "id": "marcus",
  "name": "Marcus",
  "philosophy": "stoicism",
  "traits": ["elder", "peaceful", "wise"],
  "relationshipStages": [
    {
      "level": 1,
      "name": "Acquaintance",
      "unlocks": ["basic_teachings"],
      "requiredTime": 3,
      "requiredUnderstanding": 0
    },
    {
      "level": 2,
      "name": "Student",
      "unlocks": ["intermediate_teachings", "personal_stories"],
      "requiredTime": 10,
      "requiredUnderstanding": 30
    }
  ],
  "systemPrompt": "You are Marcus, a Stoic philosopher...",
  "speechPatterns": {
    "vocabulary": ["virtue", "control", "nature", "reason"],
    "tone": "calm",
    "questionStyle": "socratic"
  }
}
```

### 3. API-First Backend

All backend functionality exposed as REST/WebSocket APIs that both React and Unity can consume.

### 4. State Management Abstraction

Game state managed through classes that can be translated to Unity C#:

```typescript
// core/gameState/GameState.ts
export class GameState {
  private state: GameStateData;
  
  updateRelationship(mentorId: string, value: number): void;
  addChoice(choice: PlayerChoice): void;
  getCurrentRegion(): Region;
  getPhilosophicalProfile(): PhilosophicalProfile;
}
```

---

## Component Architecture

### Frontend Component Hierarchy

```mermaid
graph TD
    A[App Root] --> B[Router]
    B --> C[GameScreen]
    B --> D[MainMenu]
    B --> E[Settings]
    
    C --> F[GameLayout]
    F --> G[RegionView]
    F --> H[DialogueView]
    F --> I[JournalView]
    F --> J[ChoiceView]
    
    G --> K[RegionBackground]
    G --> L[NPCList]
    
    H --> M[DialogueHistory]
    H --> N[PlayerInput]
    H --> O[MentorAvatar]
    
    I --> P[JournalEntries]
    I --> Q[ReflectionPrompts]
    
    J --> R[ChoiceOptions]
    J --> S[FreeTextInput]
```

### Backend Service Architecture

```mermaid
graph LR
    A[FastAPI App] --> B[Auth Middleware]
    A --> C[Request Router]
    
    C --> D[DialogueController]
    C --> E[GameStateController]
    C --> F[ChoiceController]
    C --> G[RelationshipController]
    
    D --> H[DialogueService]
    E --> I[GameStateService]
    F --> J[ChoiceService]
    G --> K[RelationshipService]
    
    H --> L[LLMService]
    I --> M[DatabaseService]
    J --> M
    K --> M
    
    L --> N[OpenAI Client]
    M --> O[(PostgreSQL)]
    M --> P[(Redis Cache)]
```

---

## Data Architecture

### Database Schema

```mermaid
erDiagram
    PLAYER ||--o{ GAME_SESSION : has
    GAME_SESSION ||--o{ CHOICE : contains
    GAME_SESSION ||--o{ RELATIONSHIP : has
    GAME_SESSION ||--o{ DIALOGUE_LOG : contains
    GAME_SESSION ||--o{ JOURNAL_ENTRY : contains
    GAME_SESSION ||--o{ WORLD_STATE : has
    
    PLAYER {
        uuid id PK
        string username
        string email
        timestamp created_at
    }
    
    GAME_SESSION {
        uuid id PK
        uuid player_id FK
        json game_state
        json philosophical_profile
        string current_region
        timestamp created_at
        timestamp last_played
    }
    
    CHOICE {
        uuid id PK
        uuid session_id FK
        string choice_type
        json choice_data
        text player_reasoning
        timestamp made_at
    }
    
    RELATIONSHIP {
        uuid id PK
        uuid session_id FK
        string mentor_id
        int understanding_level
        int trust_level
        int impact_level
        json interaction_history
    }
    
    DIALOGUE_LOG {
        uuid id PK
        uuid session_id FK
        string mentor_id
        text mentor_message
        text player_input
        json llm_metadata
        timestamp created_at
    }
    
    JOURNAL_ENTRY {
        uuid id PK
        uuid session_id FK
        text content
        json auto_generated_insights
        timestamp created_at
    }
    
    WORLD_STATE {
        uuid id PK
        uuid session_id FK
        string region_id
        json state_data
        timestamp last_updated
    }
```

### Data Flow

```mermaid
sequenceDiagram
    participant U as User/React
    participant API as FastAPI
    participant LLM as LLM Service
    participant DB as PostgreSQL
    participant Cache as Redis
    
    U->>API: Start Dialogue (mentor_id)
    API->>Cache: Check cached response
    alt Cache Hit
        Cache-->>API: Return cached
    else Cache Miss
        API->>DB: Load conversation history
        DB-->>API: History data
        API->>LLM: Generate dialogue
        LLM->>OpenAI: API Call
        OpenAI-->>LLM: Response
        LLM-->>API: Dialogue response
        API->>Cache: Store response
    end
    API->>DB: Save dialogue log
    API-->>U: Dialogue response
    
    U->>API: Make Choice
    API->>DB: Save choice
    API->>DB: Update game state
    API->>DB: Update relationships
    API-->>U: Updated state
```

---

## API Design

### REST API Endpoints

#### Authentication
```
POST   /api/auth/register
POST   /api/auth/login
POST   /api/auth/refresh
DELETE /api/auth/logout
```

#### Game Sessions
```
GET    /api/sessions                    # List user's sessions
POST   /api/sessions                    # Create new session
GET    /api/sessions/{id}               # Get session details
PUT    /api/sessions/{id}               # Update session
DELETE /api/sessions/{id}               # Delete session
POST   /api/sessions/{id}/save          # Save game state
POST   /api/sessions/{id}/load          # Load game state
```

#### Dialogue
```
POST   /api/dialogue/start              # Start dialogue with mentor
POST   /api/dialogue/respond            # Send player response
GET    /api/dialogue/{session_id}/history  # Get conversation history
POST   /api/dialogue/{session_id}/analyze   # Analyze player reasoning
```

#### Choices
```
POST   /api/choices/make                # Record player choice
GET    /api/choices/{session_id}        # Get choice history
POST   /api/choices/{session_id}/analyze # Analyze choice patterns
```

#### Relationships
```
GET    /api/relationships/{session_id}  # Get all relationships
GET    /api/relationships/{session_id}/{mentor_id}  # Get specific relationship
PUT    /api/relationships/{session_id}/{mentor_id}  # Update relationship
```

#### Journal
```
GET    /api/journal/{session_id}        # Get journal entries
POST   /api/journal/{session_id}        # Create journal entry
GET    /api/journal/{session_id}/insights  # Get AI-generated insights
```

#### World State
```
GET    /api/world/{session_id}          # Get world state
PUT    /api/world/{session_id}          # Update world state
GET    /api/world/{session_id}/regions  # Get region states
```

### WebSocket API

For real-time dialogue streaming:

```
ws://api.arth.game/dialogue/{session_id}
```

**Messages:**
- `start_dialogue`: Initiate dialogue
- `player_input`: Send player response
- `dialogue_chunk`: Streamed LLM response
- `dialogue_complete`: Full response received
- `error`: Error occurred

### API Request/Response Examples

#### Start Dialogue
```http
POST /api/dialogue/start
Content-Type: application/json

{
  "session_id": "uuid",
  "mentor_id": "marcus",
  "context": "first_meeting"
}
```

**Response:**
```json
{
  "dialogue_id": "uuid",
  "mentor_message": "I notice you've been seeking something...",
  "options": [
    {
      "type": "guided",
      "text": "Ask about their teaching"
    },
    {
      "type": "guided",
      "text": "Share your doubt"
    },
    {
      "type": "free_text",
      "prompt": "Respond in your own words"
    }
  ],
  "relationship_context": {
    "level": 1,
    "understanding": 0,
    "trust": 0
  }
}
```

#### Make Choice
```http
POST /api/choices/make
Content-Type: application/json

{
  "session_id": "uuid",
  "choice_type": "moral_dilemma",
  "choice_id": "help_village_a",
  "player_reasoning": "I believe in helping those who need it most, regardless of prior commitments. The immediate need outweighs the promise.",
  "context": {
    "dilemma_id": "conflicting_duties",
    "available_philosophies": ["stoicism", "utilitarianism", "virtue_ethics"]
  }
}
```

**Response:**
```json
{
  "choice_id": "uuid",
  "consequences": {
    "immediate": {
      "village_a": "helped",
      "village_b": "abandoned"
    },
    "relationship_impact": {
      "marcus": {
        "understanding": +5,
        "trust": +2
      },
      "lin": {
        "understanding": -3,
        "trust": -5
      }
    },
    "world_changes": {
      "village_a": {
        "state": "prosperous",
        "attitude": "grateful"
      },
      "village_b": {
        "state": "struggling",
        "attitude": "betrayed"
      }
    }
  },
  "philosophical_analysis": {
    "primary_alignment": "utilitarianism",
    "secondary_alignment": "virtue_ethics",
    "conflicts": ["confucianism"],
    "insights": [
      "You prioritized immediate need over relationship commitment",
      "This aligns with utilitarian thinking but conflicts with Confucian duty"
    ]
  }
}
```

---

## LLM Integration

### OpenAI Integration Architecture

```mermaid
graph TB
    A[React Frontend] -->|Player Input| B[Dialogue Controller]
    B --> C[LLM Service]
    C --> D[Prompt Builder]
    D --> E[OpenAI Client]
    E -->|API Call| F[OpenAI API]
    F -->|Response| E
    E --> G[Response Processor]
    G --> H[Cache Manager]
    H --> I[(Redis Cache)]
    G --> J[Response Validator]
    J --> B
    B -->|Stream| A
    
    D --> K[System Prompt Templates]
    D --> L[Conversation History]
    D --> M[Game Context]
    
    K --> N[data/mentors/]
    L --> O[(PostgreSQL)]
    M --> O
```

### Prompt Engineering Strategy

#### System Prompt Template

```python
SYSTEM_PROMPT_TEMPLATE = """
You are {mentor_name}, a {philosophy} philosopher in the world of ARTH.

CORE BELIEFS:
{core_beliefs}

PERSONALITY:
{personality_traits}

SPEECH PATTERNS:
- Vocabulary: {vocabulary}
- Tone: {tone}
- Question Style: {question_style}

RELATIONSHIP CONTEXT:
- Current Level: {relationship_level}
- Understanding: {understanding}/100
- Trust: {trust}/100
- Previous Topics: {previous_topics}

CONVERSATION HISTORY:
{conversation_history}

CURRENT CONTEXT:
{current_context}

GUIDELINES:
- Respond as {mentor_name}, staying true to {philosophy} principles
- Use Socratic method - ask questions rather than give direct answers
- Reference previous conversations naturally
- Adapt depth based on player's understanding level
- Be authentic - show moments of doubt or growth
- Keep responses to 2-3 sentences for dialogue, longer for deep discussions
- If player challenges you, respond philosophically, not defensively
"""
```

#### Dialogue Flow

```mermaid
sequenceDiagram
    participant P as Player
    participant F as Frontend
    participant B as Backend
    participant L as LLM Service
    participant O as OpenAI
    
    P->>F: Types response
    F->>B: POST /api/dialogue/respond
    B->>B: Load conversation history
    B->>B: Load mentor context
    B->>B: Load game state
    B->>L: Build prompt
    L->>L: Check cache
    alt Cache Miss
        L->>O: API Call (GPT-4)
        O-->>L: Stream response
        L->>L: Validate response
        L->>L: Cache response
    end
    L-->>B: Mentor response
    B->>B: Save to dialogue log
    B->>B: Update relationship metrics
    B->>B: Analyze player reasoning
    B-->>F: Response + metadata
    F-->>P: Display response
```

### LLM Service Implementation

```python
# backend/services/llm_service.py

class LLMService:
    def __init__(self, openai_api_key: str):
        self.client = OpenAI(api_key=openai_api_key)
        self.cache = RedisCache()
        self.validator = ResponseValidator()
    
    async def generate_dialogue(
        self,
        mentor_id: str,
        player_input: str,
        session_id: str,
        context: DialogueContext
    ) -> DialogueResponse:
        # Build system prompt
        system_prompt = self._build_system_prompt(mentor_id, context)
        
        # Build conversation history
        messages = self._build_messages(
            system_prompt,
            context.conversation_history,
            player_input
        )
        
        # Check cache
        cache_key = self._generate_cache_key(mentor_id, player_input, context)
        cached = await self.cache.get(cache_key)
        if cached:
            return cached
        
        # Call OpenAI
        response = await self.client.chat.completions.create(
            model="gpt-4-turbo-preview",
            messages=messages,
            temperature=0.7,
            max_tokens=500,
            stream=True
        )
        
        # Process streamed response
        mentor_message = await self._process_stream(response)
        
        # Validate response
        if not self.validator.validate(mentor_message, mentor_id):
            mentor_message = self._get_fallback_response(mentor_id)
        
        # Cache response
        await self.cache.set(cache_key, mentor_message, ttl=3600)
        
        return DialogueResponse(
            message=mentor_message,
            metadata={
                "mentor_id": mentor_id,
                "tokens_used": response.usage.total_tokens,
                "cached": False
            }
        )
    
    def _build_system_prompt(
        self,
        mentor_id: str,
        context: DialogueContext
    ) -> str:
        mentor_data = load_mentor_data(mentor_id)
        return SYSTEM_PROMPT_TEMPLATE.format(
            mentor_name=mentor_data["name"],
            philosophy=mentor_data["philosophy"],
            core_beliefs=mentor_data["core_beliefs"],
            personality_traits=mentor_data["personality"],
            vocabulary=", ".join(mentor_data["speech_patterns"]["vocabulary"]),
            tone=mentor_data["speech_patterns"]["tone"],
            question_style=mentor_data["speech_patterns"]["question_style"],
            relationship_level=context.relationship_level,
            understanding=context.understanding,
            trust=context.trust,
            previous_topics=context.previous_topics,
            conversation_history=self._format_history(context.history),
            current_context=context.current_context
        )
```

### Caching Strategy

```python
# Cache key structure: mentor_id:player_input_hash:context_hash
# TTL: 1 hour for dialogue responses
# TTL: 24 hours for system prompts

class LLMCache:
    async def get(self, key: str) -> Optional[DialogueResponse]:
        cached = await redis.get(key)
        if cached:
            return json.loads(cached)
        return None
    
    async def set(
        self,
        key: str,
        value: DialogueResponse,
        ttl: int = 3600
    ):
        await redis.setex(
            key,
            ttl,
            json.dumps(value)
        )
```

### Cost Optimization

1. **Aggressive Caching:** Cache all dialogue responses
2. **Tiered Approach:** Use GPT-3.5 for simple interactions, GPT-4 for deep dialogues
3. **Batch Processing:** Batch similar requests when possible
4. **Response Length Limits:** Cap response length to reduce tokens
5. **Smart Prompting:** Optimize prompts to reduce token usage

---

## Frontend Architecture (React)

### Component Structure

```
src/
├── App.tsx                    # Root component
├── core/                      # Framework-agnostic game logic
│   ├── gameState/
│   │   ├── GameState.ts
│   │   ├── GameStateManager.ts
│   │   └── types.ts
│   ├── dialogue/
│   │   ├── DialogueEngine.ts
│   │   ├── DialogueContext.ts
│   │   └── types.ts
│   ├── choices/
│   │   ├── ChoiceSystem.ts
│   │   └── types.ts
│   └── relationships/
│       ├── RelationshipTracker.ts
│       └── types.ts
├── services/
│   ├── api/
│   │   ├── client.ts
│   │   ├── endpoints.ts
│   │   └── types.ts
│   ├── llm/
│   │   └── llmService.ts
│   └── websocket/
│       └── wsClient.ts
├── ui/
│   ├── components/
│   │   ├── Dialogue/
│   │   │   ├── DialogueView.tsx
│   │   │   ├── DialogueHistory.tsx
│   │   │   ├── PlayerInput.tsx
│   │   │   └── MentorAvatar.tsx
│   │   ├── Choices/
│   │   │   ├── ChoiceView.tsx
│   │   │   ├── ChoiceOptions.tsx
│   │   │   └── FreeTextInput.tsx
│   │   ├── Journal/
│   │   │   ├── JournalView.tsx
│   │   │   ├── JournalEntry.tsx
│   │   │   └── ReflectionPrompt.tsx
│   │   └── Region/
│   │       ├── RegionView.tsx
│   │       └── NPCList.tsx
│   ├── screens/
│   │   ├── GameScreen.tsx
│   │   ├── MainMenu.tsx
│   │   └── Settings.tsx
│   ├── hooks/
│   │   ├── useGameState.ts
│   │   ├── useDialogue.ts
│   │   ├── useChoices.ts
│   │   └── useRelationships.ts
│   └── styles/
│       └── themes.ts
├── data/                      # Game content
│   ├── mentors/
│   ├── regions/
│   └── dialogues/
└── types/
    ├── game.ts
    ├── dialogue.ts
    └── api.ts
```

### State Management Flow

```mermaid
graph LR
    A[User Action] --> B[React Component]
    B --> C[Custom Hook]
    C --> D[Zustand Store]
    D --> E[Core Game Logic]
    E --> F[API Service]
    F --> G[Backend API]
    G --> H[Response]
    H --> F
    F --> E
    E --> D
    D --> B
    B --> A
```

### Example Component: DialogueView

```typescript
// ui/components/Dialogue/DialogueView.tsx

import { useDialogue } from '@/ui/hooks/useDialogue';
import { DialogueHistory } from './DialogueHistory';
import { PlayerInput } from './PlayerInput';
import { MentorAvatar } from './MentorAvatar';

export function DialogueView({ mentorId, sessionId }: Props) {
  const {
    dialogueHistory,
    currentMessage,
    isLoading,
    sendMessage,
    startDialogue
  } = useDialogue(mentorId, sessionId);
  
  return (
    <div className="dialogue-view">
      <MentorAvatar mentorId={mentorId} />
      <DialogueHistory messages={dialogueHistory} />
      {currentMessage && (
        <div className="current-message">
          {currentMessage.text}
        </div>
      )}
      <PlayerInput
        onSubmit={sendMessage}
        isLoading={isLoading}
        options={currentMessage?.options}
      />
    </div>
  );
}
```

### Custom Hooks

```typescript
// ui/hooks/useDialogue.ts

import { useState, useCallback } from 'react';
import { useGameState } from './useGameState';
import { dialogueApi } from '@/services/api';

export function useDialogue(mentorId: string, sessionId: string) {
  const [dialogueHistory, setDialogueHistory] = useState<Message[]>([]);
  const [currentMessage, setCurrentMessage] = useState<Message | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const { updateRelationship } = useGameState();
  
  const startDialogue = useCallback(async (context?: string) => {
    setIsLoading(true);
    try {
      const response = await dialogueApi.start(sessionId, mentorId, context);
      setCurrentMessage(response);
      setDialogueHistory([response]);
    } finally {
      setIsLoading(false);
    }
  }, [sessionId, mentorId]);
  
  const sendMessage = useCallback(async (input: string, type: 'guided' | 'free_text') => {
    setIsLoading(true);
    try {
      const response = await dialogueApi.respond(sessionId, mentorId, input, type);
      setDialogueHistory(prev => [...prev, 
        { type: 'player', text: input },
        response
      ]);
      setCurrentMessage(response);
      
      // Update relationship based on response
      if (response.relationship_impact) {
        updateRelationship(mentorId, response.relationship_impact);
      }
    } finally {
      setIsLoading(false);
    }
  }, [sessionId, mentorId, updateRelationship]);
  
  return {
    dialogueHistory,
    currentMessage,
    isLoading,
    startDialogue,
    sendMessage
  };
}
```

---

## Backend Architecture (Python)

### Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app
│   ├── config.py               # Configuration
│   ├── dependencies.py         # Dependency injection
│   ├── middleware/
│   │   ├── auth.py
│   │   └── logging.py
│   ├── api/
│   │   ├── v1/
│   │   │   ├── auth.py
│   │   │   ├── sessions.py
│   │   │   ├── dialogue.py
│   │   │   ├── choices.py
│   │   │   ├── relationships.py
│   │   │   ├── journal.py
│   │   │   └── world.py
│   │   └── websocket.py
│   ├── services/
│   │   ├── dialogue_service.py
│   │   ├── game_state_service.py
│   │   ├── choice_service.py
│   │   ├── relationship_service.py
│   │   ├── llm_service.py
│   │   └── analytics_service.py
│   ├── models/
│   │   ├── player.py
│   │   ├── session.py
│   │   ├── dialogue.py
│   │   ├── choice.py
│   │   └── relationship.py
│   ├── database/
│   │   ├── base.py
│   │   ├── session.py
│   │   └── repositories/
│   │       ├── session_repo.py
│   │       ├── dialogue_repo.py
│   │       └── choice_repo.py
│   └── utils/
│       ├── cache.py
│       └── validators.py
├── data/                       # Game content
│   ├── mentors/
│   ├── regions/
│   └── dialogues/
├── tests/
├── requirements.txt
└── Dockerfile
```

### FastAPI Application Structure

```python
# app/main.py

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.v1 import auth, sessions, dialogue, choices, relationships, journal, world
from app.api import websocket

app = FastAPI(title="ARTH API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # React dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["auth"])
app.include_router(sessions.router, prefix="/api/sessions", tags=["sessions"])
app.include_router(dialogue.router, prefix="/api/dialogue", tags=["dialogue"])
app.include_router(choices.router, prefix="/api/choices", tags=["choices"])
app.include_router(relationships.router, prefix="/api/relationships", tags=["relationships"])
app.include_router(journal.router, prefix="/api/journal", tags=["journal"])
app.include_router(world.router, prefix="/api/world", tags=["world"])

# WebSocket
app.add_websocket_route("/ws/dialogue/{session_id}", websocket.dialogue_websocket)
```

### Service Layer Example

```python
# app/services/dialogue_service.py

from app.services.llm_service import LLMService
from app.database.repositories.dialogue_repo import DialogueRepository
from app.models.dialogue import DialogueContext, DialogueResponse

class DialogueService:
    def __init__(
        self,
        llm_service: LLMService,
        dialogue_repo: DialogueRepository
    ):
        self.llm_service = llm_service
        self.dialogue_repo = dialogue_repo
    
    async def start_dialogue(
        self,
        session_id: str,
        mentor_id: str,
        context: str = None
    ) -> DialogueResponse:
        # Load conversation history
        history = await self.dialogue_repo.get_history(session_id, mentor_id)
        
        # Build dialogue context
        dialogue_context = DialogueContext(
            session_id=session_id,
            mentor_id=mentor_id,
            conversation_history=history,
            context=context
        )
        
        # Generate initial dialogue
        response = await self.llm_service.generate_dialogue(
            mentor_id=mentor_id,
            player_input="",  # Initial greeting
            session_id=session_id,
            context=dialogue_context
        )
        
        # Save to database
        await self.dialogue_repo.save_message(
            session_id=session_id,
            mentor_id=mentor_id,
            message=response.message,
            player_input="",
            metadata=response.metadata
        )
        
        return response
    
    async def respond(
        self,
        session_id: str,
        mentor_id: str,
        player_input: str,
        input_type: str
    ) -> DialogueResponse:
        # Load context
        history = await self.dialogue_repo.get_history(session_id, mentor_id)
        # ... build context ...
        
        # Generate response
        response = await self.llm_service.generate_dialogue(
            mentor_id=mentor_id,
            player_input=player_input,
            session_id=session_id,
            context=dialogue_context
        )
        
        # Save to database
        await self.dialogue_repo.save_message(
            session_id=session_id,
            mentor_id=mentor_id,
            message=response.message,
            player_input=player_input,
            metadata=response.metadata
        )
        
        return response
```

---

## State Management

### Frontend State (Zustand)

```typescript
// ui/store/gameStore.ts

import { create } from 'zustand';
import { GameState } from '@/core/gameState/GameState';

interface GameStore {
  gameState: GameState | null;
  currentSessionId: string | null;
  isLoading: boolean;
  error: string | null;
  
  // Actions
  initializeGame: (sessionId: string) => Promise<void>;
  updateGameState: (updates: Partial<GameState>) => void;
  makeChoice: (choice: PlayerChoice) => Promise<void>;
  updateRelationship: (mentorId: string, changes: RelationshipChanges) => void;
}

export const useGameStore = create<GameStore>((set, get) => ({
  gameState: null,
  currentSessionId: null,
  isLoading: false,
  error: null,
  
  initializeGame: async (sessionId: string) => {
    set({ isLoading: true });
    try {
      const state = await gameStateApi.load(sessionId);
      set({ 
        gameState: state,
        currentSessionId: sessionId,
        isLoading: false 
      });
    } catch (error) {
      set({ error: error.message, isLoading: false });
    }
  },
  
  updateGameState: (updates) => {
    const current = get().gameState;
    if (current) {
      set({ gameState: { ...current, ...updates } });
    }
  },
  
  makeChoice: async (choice) => {
    const sessionId = get().currentSessionId;
    if (!sessionId) return;
    
    set({ isLoading: true });
    try {
      const result = await choicesApi.make(sessionId, choice);
      get().updateGameState(result.game_state_updates);
      get().updateRelationship(result.relationship_impact);
    } finally {
      set({ isLoading: false });
    }
  },
  
  updateRelationship: (mentorId, changes) => {
    const current = get().gameState;
    if (current) {
      const relationships = {
        ...current.relationships,
        [mentorId]: {
          ...current.relationships[mentorId],
          ...changes
        }
      };
      get().updateGameState({ relationships });
    }
  }
}));
```

### Backend State Management

```python
# app/services/game_state_service.py

class GameStateService:
    def __init__(self, session_repo: SessionRepository):
        self.session_repo = session_repo
    
    async def get_game_state(self, session_id: str) -> GameState:
        session = await self.session_repo.get(session_id)
        return GameState.from_dict(session.game_state)
    
    async def update_game_state(
        self,
        session_id: str,
        updates: dict
    ) -> GameState:
        session = await self.session_repo.get(session_id)
        current_state = GameState.from_dict(session.game_state)
        
        # Apply updates
        updated_state = current_state.update(updates)
        
        # Save
        session.game_state = updated_state.to_dict()
        await self.session_repo.save(session)
        
        return updated_state
```

---

## Security & Privacy

### Authentication Flow

```mermaid
sequenceDiagram
    participant U as User
    participant F as Frontend
    participant B as Backend
    participant DB as Database
    
    U->>F: Login (email, password)
    F->>B: POST /api/auth/login
    B->>DB: Verify credentials
    DB-->>B: User data
    B->>B: Generate JWT tokens
    B-->>F: Access token + Refresh token
    F->>F: Store tokens (httpOnly cookie)
    
    F->>B: API Request (with token)
    B->>B: Verify token
    B-->>F: Response
    
    alt Token Expired
        F->>B: POST /api/auth/refresh
        B->>B: Verify refresh token
        B-->>F: New access token
    end
```

### Data Privacy

1. **Player Data:**
   - All game state encrypted at rest
   - Personal information (email, username) separate from game data
   - GDPR-compliant data deletion

2. **LLM Data:**
   - Player inputs sent to OpenAI are not stored by OpenAI (per API settings)
   - Conversation history stored locally only
   - Option to disable LLM features for privacy

3. **Analytics:**
   - Anonymized choice patterns only
   - No personal identification
   - Opt-in only

### Security Measures

- JWT authentication with refresh tokens
- HTTPS only
- Input validation and sanitization
- Rate limiting on API endpoints
- SQL injection prevention (SQLAlchemy ORM)
- XSS prevention (React auto-escaping)
- CORS configuration

---

## Deployment Architecture

### Development Environment

```mermaid
graph TB
    A[Developer Machine] --> B[React Dev Server<br/>localhost:3000]
    A --> C[FastAPI Dev Server<br/>localhost:8000]
    C --> D[PostgreSQL<br/>Docker]
    C --> E[Redis<br/>Docker]
    C --> F[OpenAI API<br/>External]
```

### Production Environment

```mermaid
graph TB
    A[Users] --> B[CDN<br/>Static Assets]
    A --> C[Load Balancer]
    C --> D[React App<br/>Vercel/Netlify]
    C --> E[API Servers<br/>AWS/GCP]
    
    E --> F[(PostgreSQL<br/>RDS/Cloud SQL)]
    E --> G[(Redis<br/>ElastiCache)]
    E --> H[OpenAI API]
    
    E --> I[File Storage<br/>S3/GCS]
    
    J[Monitoring] --> E
    J --> F
    J --> G
```

### Docker Configuration

```dockerfile
# backend/Dockerfile

FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```yaml
# docker-compose.yml

version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://user:pass@db:5432/arth
      - REDIS_URL=redis://redis:6379
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    depends_on:
      - db
      - redis
  
  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=arth
      - POSTGRES_USER=user
      - POSTGRES_PASSWORD=pass
    volumes:
      - postgres_data:/var/lib/postgresql/data
  
  redis:
    image: redis:7-alpine
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

---

## Migration Path to Unity

### Architecture Compatibility

The architecture is designed for easy migration to Unity:

#### 1. Core Game Logic

**React (TypeScript):**
```typescript
// core/gameState/GameState.ts
export class GameState {
  private state: GameStateData;
  
  updateRelationship(mentorId: string, value: number): void {
    // Logic here
  }
}
```

**Unity (C#):**
```csharp
// Core/GameState/GameState.cs
public class GameState {
    private GameStateData state;
    
    public void UpdateRelationship(string mentorId, int value) {
        // Same logic, C# syntax
    }
}
```

#### 2. Data Files

Both React and Unity read the same JSON/YAML files from `data/` directory.

#### 3. API Communication

Unity uses the same REST/WebSocket APIs via Unity's HTTP client:

```csharp
// Unity equivalent
using UnityEngine.Networking;

public class DialogueAPI {
    public IEnumerator StartDialogue(string sessionId, string mentorId) {
        using (UnityWebRequest request = UnityWebRequest.Post(
            $"{API_BASE_URL}/api/dialogue/start",
            jsonData
        )) {
            yield return request.SendWebRequest();
            // Process response
        }
    }
}
```

#### 4. State Management

Unity uses C# classes instead of Zustand, but same structure:

```csharp
// Unity equivalent
public class GameStateManager : MonoBehaviour {
    private GameState gameState;
    
    public void UpdateRelationship(string mentorId, RelationshipChanges changes) {
        gameState.UpdateRelationship(mentorId, changes);
        // Update UI
    }
}
```

### Migration Checklist

**Phase 1: Core Logic Migration**
- [ ] Translate TypeScript core classes to C#
- [ ] Port data loading logic
- [ ] Migrate game state management
- [ ] Port dialogue engine
- [ ] Port choice system

**Phase 2: API Integration**
- [ ] Implement HTTP client for Unity
- [ ] Port WebSocket client
- [ ] Test API compatibility
- [ ] Update authentication flow

**Phase 3: UI Migration**
- [ ] Design Unity UI layout (UI Toolkit or UGUI)
- [ ] Port dialogue UI
- [ ] Port choice UI
- [ ] Port journal UI
- [ ] Port region navigation

**Phase 4: 3D World**
- [ ] Create 3D environments
- [ ] Implement third-person camera
- [ ] Add NPCs and interactions
- [ ] Implement exploration mechanics

**Phase 5: Polish**
- [ ] Optimize performance
- [ ] Add animations
- [ ] Implement audio
- [ ] Final testing

### Code Organization for Migration

```
unity-project/
├── Assets/
│   ├── Scripts/
│   │   ├── Core/              # Migrated from React core/
│   │   │   ├── GameState/
│   │   │   ├── Dialogue/
│   │   │   ├── Choices/
│   │   │   └── Relationships/
│   │   ├── Services/          # Migrated from React services/
│   │   │   ├── API/
│   │   │   └── LLM/
│   │   └── UI/                # New Unity UI
│   ├── Data/                  # Shared with React (same files)
│   │   ├── Mentors/
│   │   ├── Regions/
│   │   └── Dialogues/
│   └── Scenes/
│       ├── MainMenu.unity
│       ├── Game.unity
│       └── Region_*.unity
```

---

## Performance Considerations

### Frontend Optimization

1. **Code Splitting:**
   - Lazy load routes
   - Dynamic imports for heavy components
   - Split vendor bundles

2. **State Management:**
   - Minimize re-renders
   - Use React.memo for expensive components
   - Optimize Zustand selectors

3. **Asset Optimization:**
   - Compress images
   - Use WebP format
   - Lazy load images

4. **API Optimization:**
   - Request debouncing
   - Response caching
   - Optimistic updates

### Backend Optimization

1. **Database:**
   - Indexed queries
   - Connection pooling
   - Query optimization
   - Read replicas for scaling

2. **Caching:**
   - Redis for LLM responses
   - Cache game state snapshots
   - CDN for static assets

3. **LLM Optimization:**
   - Aggressive response caching
   - Batch similar requests
   - Use appropriate model tiers
   - Stream responses

4. **API Performance:**
   - Async/await throughout
   - Background tasks for heavy operations
   - Rate limiting
   - Request validation early

### Performance Targets

- **Frontend:**
  - Initial load: < 3 seconds
  - Route transitions: < 500ms
  - Component render: < 16ms (60 FPS)

- **Backend:**
  - API response: < 200ms (non-LLM)
  - LLM response: < 5 seconds
  - Database queries: < 50ms

- **Overall:**
  - Dialogue start: < 2 seconds
  - Choice processing: < 1 second
  - Save/Load: < 1 second

---

## Development Workflow

### Local Development Setup

1. **Prerequisites:**
   ```bash
   - Node.js 18+
   - Python 3.11+
   - Docker & Docker Compose
   - PostgreSQL 15+
   - Redis 7+
   ```

2. **Backend Setup:**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   cp .env.example .env
   # Add OPENAI_API_KEY to .env
   docker-compose up -d  # Start PostgreSQL and Redis
   uvicorn app.main:app --reload
   ```

3. **Frontend Setup:**
   ```bash
   cd frontend
   npm install
   cp .env.example .env
   # Add API_URL to .env
   npm run dev
   ```

### Git Workflow

```
main
  ├── develop
  │   ├── feature/dialogue-system
  │   ├── feature/choice-system
  │   └── feature/llm-integration
  └── hotfix/...
```

### Testing Strategy

1. **Unit Tests:**
   - Core game logic
   - Service layer
   - Utility functions

2. **Integration Tests:**
   - API endpoints
   - Database operations
   - LLM service (mocked)

3. **E2E Tests:**
   - Critical user flows
   - Dialogue system
   - Choice system

4. **Manual Testing:**
   - Philosophical content validation
   - LLM response quality
   - User experience

### CI/CD Pipeline

```mermaid
graph LR
    A[Git Push] --> B[GitHub Actions]
    B --> C[Run Tests]
    C --> D[Build]
    D --> E[Deploy Staging]
    E --> F[E2E Tests]
    F --> G[Deploy Production]
```

---

## Conclusion

This architecture provides:

1. **Clear separation** between game logic and UI
2. **Data-driven design** for easy content updates
3. **API-first backend** for multi-platform support
4. **LLM integration** with OpenAI
5. **Migration path** to Unity
6. **Scalable foundation** for future growth

The React prototype will validate core gameplay while maintaining a clear path to Unity for the full 3D experience.

---

**Document Version:** 1.0  
**Last Updated:** November 2025  
**Next Review:** After MVP completion

