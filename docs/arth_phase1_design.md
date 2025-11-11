# ARTH Phase 1 - Detailed Design Specification

**Version:** 1.0  
**Last Updated:** November 2025  
**Status:** Design Phase  
**Phase:** 1 - Core Dialogue & Single Mentor (MVP)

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

### Phase 1 Goals

Phase 1 delivers a **Minimum Viable Product (MVP)** that validates the core gameplay loop:

1. **Player Authentication** - Users can register and log in
2. **Game Session Management** - Create, save, and load game sessions
3. **Dialogue System** - Interactive dialogue with one mentor (Marcus - Stoic)
4. **Choice System** - Player choices affect dialogue flow
5. **LLM Integration** - OpenAI-powered dynamic dialogue responses
6. **Basic UI** - Functional, clean interface for gameplay

### Success Criteria

- ✅ Player can complete a full dialogue session with Marcus
- ✅ Choices meaningfully affect dialogue responses
- ✅ Game state persists across sessions
- ✅ LLM responses are contextually appropriate and engaging
- ✅ UI is intuitive and responsive
- ✅ ~15-30 minutes of playable content
- ✅ Zero critical bugs
- ✅ API response time < 500ms (non-LLM)
- ✅ LLM response time < 10s

### Scope Boundaries

**In Scope:**
- Single mentor (Marcus - Stoic)
- Basic dialogue system with guided choices
- Save/load functionality
- Authentication
- Basic game state management
- LLM integration for dialogue

**Out of Scope (Future Phases):**
- Multiple mentors
- Relationship tracking
- Regions/world state
- Journal system
- Free-text reasoning analysis
- Advanced choice systems
- Philosophical profile tracking

---

## System Architecture

### Phase 1 Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        A[React Frontend<br/>TypeScript]
        A1[UI Components]
        A2[Game Logic Core]
        A3[Zustand Store]
        A --> A1
        A --> A2
        A --> A3
    end
    
    subgraph "API Layer"
        B[FastAPI Backend<br/>Python]
        B1[Auth Router]
        B2[Session Router]
        B3[Dialogue Router]
        B --> B1
        B --> B2
        B --> B3
    end
    
    subgraph "Service Layer"
        C1[Auth Service]
        C2[Session Service]
        C3[Dialogue Service]
        C4[LLM Service]
    end
    
    subgraph "Data Layer"
        D1[(PostgreSQL<br/>Game State)]
        D2[(Redis<br/>Cache - Optional)]
    end
    
    subgraph "External"
        E1[OpenAI API]
    end
    
    A -->|HTTP| B
    B1 --> C1
    B2 --> C2
    B3 --> C3
    C3 --> C4
    C1 --> D1
    C2 --> D1
    C3 --> D1
    C4 --> E1
    C4 --> D2
```

### Technology Stack

**Frontend:**
- React 18.2+
- TypeScript 5.0+
- Vite 5.0+ (build tool)
- React Router 6.0+
- Zustand 4.0+ (state management)
- Axios 1.0+ (HTTP client)
- CSS Modules (styling)

**Backend:**
- Python 3.11+
- FastAPI 0.104+
- SQLAlchemy 2.0+ (ORM)
- Alembic (migrations)
- Pydantic 2.0+ (validation)
- python-jose (JWT)
- passlib (password hashing)
- openai (OpenAI SDK)

**Database:**
- PostgreSQL 15+
- Redis 7+ (optional for Phase 1)

**Development:**
- Docker & Docker Compose
- pytest (testing)
- Black (code formatting)
- mypy (type checking)

---

## Database Design

### Phase 1 Schema

```mermaid
erDiagram
    USER ||--o{ GAME_SESSION : has
    GAME_SESSION ||--o{ DIALOGUE_LOG : contains
    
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
```

### Database Tables

#### users

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_username ON users(username);
```

#### game_sessions

```sql
CREATE TABLE game_sessions (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    session_name VARCHAR(100) NOT NULL DEFAULT 'New Game',
    game_state JSONB NOT NULL DEFAULT '{}',
    current_mentor_id VARCHAR(50),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_played_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_game_sessions_user_id ON game_sessions(user_id);
CREATE INDEX idx_game_sessions_last_played ON game_sessions(last_played_at DESC);
```

#### dialogue_logs

```sql
CREATE TABLE dialogue_logs (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id UUID NOT NULL REFERENCES game_sessions(id) ON DELETE CASCADE,
    mentor_id VARCHAR(50) NOT NULL,
    mentor_message TEXT NOT NULL,
    player_input TEXT,
    input_type VARCHAR(20) NOT NULL, -- 'guided', 'free_text', 'none'
    choice_data JSONB,
    llm_metadata JSONB,
    sequence_number INTEGER NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_dialogue_logs_session_id ON dialogue_logs(session_id);
CREATE INDEX idx_dialogue_logs_sequence ON dialogue_logs(session_id, sequence_number);
```

### Game State Structure (JSONB)

```typescript
interface GameState {
  // Phase 1 fields
  currentMentor: string | null;  // 'marcus' or null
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
  
  // Placeholder fields for Phase 2+ (empty for now)
  relationships: Record<string, any>;  // Empty object
  philosophicalProfile: Record<string, any>;  // Empty object
  worldState: Record<string, any>;  // Empty object
}
```

---

## API Specifications

### Base URL

- **Development:** `http://localhost:8000`
- **Production:** `https://api.arth.game` (TBD)

### Authentication

All endpoints except `/api/auth/*` require JWT authentication via `Authorization: Bearer <token>` header.

### API Endpoints

#### Authentication Endpoints

##### POST /api/auth/register

Register a new user.

**Request:**
```json
{
  "username": "player123",
  "email": "player@example.com",
  "password": "securePassword123"
}
```

**Response (201):**
```json
{
  "user": {
    "id": "uuid",
    "username": "player123",
    "email": "player@example.com",
    "created_at": "2025-11-10T10:00:00Z"
  },
  "access_token": "jwt_token_here",
  "token_type": "bearer"
}
```

**Errors:**
- `400`: Validation error (username/email already exists, invalid format)
- `422`: Invalid input data

##### POST /api/auth/login

Login with username/email and password.

**Request:**
```json
{
  "username": "player123",  // or email
  "password": "securePassword123"
}
```

**Response (200):**
```json
{
  "access_token": "jwt_token_here",
  "token_type": "bearer",
  "user": {
    "id": "uuid",
    "username": "player123",
    "email": "player@example.com"
  }
}
```

**Errors:**
- `401`: Invalid credentials
- `422`: Invalid input data

##### POST /api/auth/refresh

Refresh access token (if refresh tokens implemented).

**Response (200):**
```json
{
  "access_token": "new_jwt_token_here",
  "token_type": "bearer"
}
```

#### Game Session Endpoints

##### GET /api/sessions

List all game sessions for the authenticated user.

**Response (200):**
```json
{
  "sessions": [
    {
      "id": "uuid",
      "session_name": "My First Journey",
      "current_mentor_id": "marcus",
      "created_at": "2025-11-10T10:00:00Z",
      "last_played_at": "2025-11-10T15:30:00Z"
    }
  ]
}
```

##### POST /api/sessions

Create a new game session.

**Request:**
```json
{
  "session_name": "My First Journey"  // Optional, defaults to "New Game"
}
```

**Response (201):**
```json
{
  "id": "uuid",
  "session_name": "My First Journey",
  "game_state": {
    "currentMentor": null,
    "dialogueState": {
      "currentSequence": 0,
      "lastMentorMessage": null,
      "lastPlayerInput": null
    },
    "choices": []
  },
  "current_mentor_id": null,
  "created_at": "2025-11-10T10:00:00Z"
}
```

##### GET /api/sessions/{session_id}

Get a specific game session.

**Response (200):**
```json
{
  "id": "uuid",
  "session_name": "My First Journey",
  "game_state": { /* GameState object */ },
  "current_mentor_id": "marcus",
  "created_at": "2025-11-10T10:00:00Z",
  "last_played_at": "2025-11-10T15:30:00Z"
}
```

**Errors:**
- `404`: Session not found
- `403`: Session belongs to another user

##### PUT /api/sessions/{session_id}

Update game session (save game state).

**Request:**
```json
{
  "session_name": "Updated Name",  // Optional
  "game_state": { /* GameState object */ }  // Optional
}
```

**Response (200):**
```json
{
  "id": "uuid",
  "session_name": "Updated Name",
  "game_state": { /* Updated GameState */ },
  "updated_at": "2025-11-10T16:00:00Z"
}
```

##### DELETE /api/sessions/{session_id}

Delete a game session.

**Response (204):** No content

**Errors:**
- `404`: Session not found
- `403`: Session belongs to another user

#### Dialogue Endpoints

##### POST /api/dialogue/start

Start a dialogue with a mentor.

**Request:**
```json
{
  "session_id": "uuid",
  "mentor_id": "marcus",
  "context": "first_meeting"  // Optional: 'first_meeting', 'continue', 'return'
}
```

**Response (200):**
```json
{
  "dialogue_id": "uuid",
  "mentor_message": "I notice you've been seeking something... Tell me, what brings you here?",
  "options": [
    {
      "id": "opt_1",
      "type": "guided",
      "text": "I'm searching for meaning in my life",
      "description": "Share your existential search"
    },
    {
      "id": "opt_2",
      "type": "guided",
      "text": "I don't know why I'm here",
      "description": "Express uncertainty"
    },
    {
      "id": "opt_3",
      "type": "guided",
      "text": "I heard you could help me understand things",
      "description": "Seek guidance"
    }
  ],
  "sequence_number": 1,
  "metadata": {
    "mentor_id": "marcus",
    "context": "first_meeting",
    "tokens_used": 150,
    "cached": false
  }
}
```

**Errors:**
- `404`: Session not found
- `400`: Invalid mentor_id or context
- `500`: LLM service error

##### POST /api/dialogue/respond

Send player response and get mentor's reply.

**Request:**
```json
{
  "session_id": "uuid",
  "mentor_id": "marcus",
  "player_input": "I'm searching for meaning in my life",
  "input_type": "guided",  // 'guided' or 'free_text'
  "choice_id": "opt_1",  // Required if input_type is 'guided'
  "sequence_number": 1  // Current sequence number
}
```

**Response (200):**
```json
{
  "dialogue_id": "uuid",
  "mentor_message": "The search for meaning is itself meaningful. But tell me, what do you control in this search?",
  "options": [
    {
      "id": "opt_4",
      "type": "guided",
      "text": "I control my actions and choices",
      "description": "Focus on personal agency"
    },
    {
      "id": "opt_5",
      "type": "guided",
      "text": "I control very little",
      "description": "Express powerlessness"
    }
  ],
  "sequence_number": 2,
  "metadata": {
    "mentor_id": "marcus",
    "tokens_used": 180,
    "cached": false,
    "response_time_ms": 3500
  }
}
```

**Errors:**
- `404`: Session not found
- `400`: Invalid input or sequence mismatch
- `500`: LLM service error

##### GET /api/dialogue/{session_id}/history

Get dialogue history for a session.

**Query Parameters:**
- `mentor_id` (optional): Filter by mentor
- `limit` (optional): Number of messages (default: 50)
- `offset` (optional): Pagination offset

**Response (200):**
```json
{
  "dialogue_history": [
    {
      "id": "uuid",
      "mentor_id": "marcus",
      "mentor_message": "I notice you've been seeking something...",
      "player_input": "I'm searching for meaning in my life",
      "input_type": "guided",
      "sequence_number": 1,
      "created_at": "2025-11-10T10:00:00Z"
    },
    {
      "id": "uuid",
      "mentor_id": "marcus",
      "mentor_message": "The search for meaning is itself meaningful...",
      "player_input": null,
      "input_type": "none",
      "sequence_number": 2,
      "created_at": "2025-11-10T10:01:00Z"
    }
  ],
  "total": 2,
  "limit": 50,
  "offset": 0
}
```

---

## Frontend Design

### Project Structure

```
frontend/
├── public/
│   └── index.html
├── src/
│   ├── core/                    # Framework-agnostic game logic
│   │   ├── gameState/
│   │   │   ├── GameState.ts
│   │   │   ├── GameStateManager.ts
│   │   │   └── types.ts
│   │   ├── dialogue/
│   │   │   ├── DialogueEngine.ts
│   │   │   └── types.ts
│   │   └── choices/
│   │       ├── ChoiceSystem.ts
│   │       └── types.ts
│   ├── services/
│   │   ├── api/
│   │   │   ├── client.ts
│   │   │   ├── auth.ts
│   │   │   ├── sessions.ts
│   │   │   └── dialogue.ts
│   │   └── storage/
│   │       └── tokenStorage.ts
│   ├── ui/
│   │   ├── components/
│   │   │   ├── common/
│   │   │   │   ├── Button.tsx
│   │   │   │   ├── Input.tsx
│   │   │   │   ├── LoadingSpinner.tsx
│   │   │   │   └── ErrorMessage.tsx
│   │   │   ├── dialogue/
│   │   │   │   ├── DialogueView.tsx
│   │   │   │   ├── DialogueHistory.tsx
│   │   │   │   ├── PlayerInput.tsx
│   │   │   │   └── MentorAvatar.tsx
│   │   │   └── choices/
│   │   │       ├── ChoiceView.tsx
│   │   │       └── ChoiceOption.tsx
│   │   ├── screens/
│   │   │   ├── LoginScreen.tsx
│   │   │   ├── RegisterScreen.tsx
│   │   │   ├── MainMenuScreen.tsx
│   │   │   ├── GameScreen.tsx
│   │   │   └── SettingsScreen.tsx
│   │   ├── hooks/
│   │   │   ├── useAuth.ts
│   │   │   ├── useGameSession.ts
│   │   │   ├── useDialogue.ts
│   │   │   └── useChoices.ts
│   │   └── styles/
│   │       ├── theme.ts
│   │       └── globals.css
│   ├── store/
│   │   ├── authStore.ts
│   │   ├── gameStore.ts
│   │   └── dialogueStore.ts
│   ├── types/
│   │   ├── api.ts
│   │   ├── game.ts
│   │   └── dialogue.ts
│   ├── utils/
│   │   ├── validation.ts
│   │   └── formatting.ts
│   ├── App.tsx
│   ├── main.tsx
│   └── router.tsx
├── .env.example
├── package.json
├── tsconfig.json
├── vite.config.ts
└── README.md
```

### Core Game Logic

#### GameState Class

```typescript
// src/core/gameState/GameState.ts

import { GameStateData } from './types';

export class GameState {
  private state: GameStateData;

  constructor(initialState?: GameStateData) {
    this.state = initialState || this.getDefaultState();
  }

  private getDefaultState(): GameStateData {
    return {
      currentMentor: null,
      dialogueState: {
        currentSequence: 0,
        lastMentorMessage: null,
        lastPlayerInput: null,
      },
      choices: [],
      relationships: {},
      philosophicalProfile: {},
      worldState: {},
    };
  }

  getState(): GameStateData {
    return { ...this.state };
  }

  setCurrentMentor(mentorId: string | null): void {
    this.state.currentMentor = mentorId;
  }

  getCurrentMentor(): string | null {
    return this.state.currentMentor;
  }

  updateDialogueState(sequence: number, mentorMessage: string, playerInput: string | null): void {
    this.state.dialogueState = {
      currentSequence: sequence,
      lastMentorMessage: mentorMessage,
      lastPlayerInput: playerInput,
    };
  }

  addChoice(choice: Choice): void {
    this.state.choices.push({
      id: crypto.randomUUID(),
      type: choice.type,
      choiceText: choice.text,
      timestamp: new Date().toISOString(),
      context: choice.context || '',
    });
  }

  getChoices(): Choice[] {
    return [...this.state.choices];
  }

  toJSON(): string {
    return JSON.stringify(this.state);
  }

  static fromJSON(json: string): GameState {
    const data = JSON.parse(json) as GameStateData;
    return new GameState(data);
  }
}
```

#### DialogueEngine Class

```typescript
// src/core/dialogue/DialogueEngine.ts

import { DialogueMessage, DialogueOptions, DialogueContext } from './types';

export class DialogueEngine {
  /**
   * Process a dialogue response and extract structured data
   */
  processDialogueResponse(
    mentorMessage: string,
    options: DialogueOptions[],
    sequence: number
  ): DialogueMessage {
    return {
      id: crypto.randomUUID(),
      mentorMessage,
      options,
      sequence,
      timestamp: new Date().toISOString(),
    };
  }

  /**
   * Validate player input
   */
  validateInput(input: string, inputType: 'guided' | 'free_text'): boolean {
    if (inputType === 'guided') {
      // Guided inputs should match one of the provided options
      return input.length > 0;
    }
    // Free text validation (min length, max length)
    return input.length >= 3 && input.length <= 500;
  }

  /**
   * Build dialogue context for API calls
   */
  buildContext(
    sessionId: string,
    mentorId: string,
    history: DialogueMessage[],
    currentSequence: number
  ): DialogueContext {
    return {
      sessionId,
      mentorId,
      conversationHistory: history.map(msg => ({
        mentorMessage: msg.mentorMessage,
        playerInput: msg.playerInput || null,
        sequence: msg.sequence,
      })),
      currentSequence,
    };
  }
}
```

### State Management (Zustand)

#### Auth Store

```typescript
// src/store/authStore.ts

import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import { authApi } from '@/services/api/auth';
import { tokenStorage } from '@/services/storage/tokenStorage';

interface AuthState {
  user: User | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  error: string | null;
  
  login: (username: string, password: string) => Promise<void>;
  register: (username: string, email: string, password: string) => Promise<void>;
  logout: () => void;
  clearError: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      token: null,
      isAuthenticated: false,
      isLoading: false,
      error: null,

      login: async (username, password) => {
        set({ isLoading: true, error: null });
        try {
          const response = await authApi.login(username, password);
          tokenStorage.setToken(response.access_token);
          set({
            user: response.user,
            token: response.access_token,
            isAuthenticated: true,
            isLoading: false,
          });
        } catch (error: any) {
          set({
            error: error.message || 'Login failed',
            isLoading: false,
            isAuthenticated: false,
          });
          throw error;
        }
      },

      register: async (username, email, password) => {
        set({ isLoading: true, error: null });
        try {
          const response = await authApi.register(username, email, password);
          tokenStorage.setToken(response.access_token);
          set({
            user: response.user,
            token: response.access_token,
            isAuthenticated: true,
            isLoading: false,
          });
        } catch (error: any) {
          set({
            error: error.message || 'Registration failed',
            isLoading: false,
            isAuthenticated: false,
          });
          throw error;
        }
      },

      logout: () => {
        tokenStorage.removeToken();
        set({
          user: null,
          token: null,
          isAuthenticated: false,
        });
      },

      clearError: () => set({ error: null }),
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        token: state.token,
        isAuthenticated: state.isAuthenticated,
      }),
    }
  )
);
```

#### Game Store

```typescript
// src/store/gameStore.ts

import { create } from 'zustand';
import { GameState } from '@/core/gameState/GameState';
import { sessionsApi } from '@/services/api/sessions';

interface GameStore {
  currentSession: GameSession | null;
  gameState: GameState | null;
  isLoading: boolean;
  error: string | null;

  loadSession: (sessionId: string) => Promise<void>;
  createSession: (sessionName?: string) => Promise<void>;
  saveSession: () => Promise<void>;
  updateGameState: (updates: Partial<GameStateData>) => void;
}

export const useGameStore = create<GameStore>((set, get) => ({
  currentSession: null,
  gameState: null,
  isLoading: false,
  error: null,

  loadSession: async (sessionId: string) => {
    set({ isLoading: true, error: null });
    try {
      const session = await sessionsApi.getSession(sessionId);
      const gameState = GameState.fromJSON(JSON.stringify(session.game_state));
      set({
        currentSession: session,
        gameState,
        isLoading: false,
      });
    } catch (error: any) {
      set({
        error: error.message || 'Failed to load session',
        isLoading: false,
      });
      throw error;
    }
  },

  createSession: async (sessionName?: string) => {
    set({ isLoading: true, error: null });
    try {
      const session = await sessionsApi.createSession(sessionName);
      const gameState = GameState.fromJSON(JSON.stringify(session.game_state));
      set({
        currentSession: session,
        gameState,
        isLoading: false,
      });
    } catch (error: any) {
      set({
        error: error.message || 'Failed to create session',
        isLoading: false,
      });
      throw error;
    }
  },

  saveSession: async () => {
    const { currentSession, gameState } = get();
    if (!currentSession || !gameState) return;

    set({ isLoading: true });
    try {
      const updated = await sessionsApi.updateSession(currentSession.id, {
        game_state: gameState.getState(),
      });
      set({
        currentSession: updated,
        isLoading: false,
      });
    } catch (error: any) {
      set({
        error: error.message || 'Failed to save session',
        isLoading: false,
      });
      throw error;
    }
  },

  updateGameState: (updates) => {
    const { gameState } = get();
    if (!gameState) return;

    const currentState = gameState.getState();
    const newState = { ...currentState, ...updates };
    set({ gameState: new GameState(newState) });
  },
}));
```

### UI Components

#### DialogueView Component

```typescript
// src/ui/components/dialogue/DialogueView.tsx

import { useDialogue } from '@/ui/hooks/useDialogue';
import { DialogueHistory } from './DialogueHistory';
import { PlayerInput } from './PlayerInput';
import { MentorAvatar } from './MentorAvatar';
import { LoadingSpinner } from '@/ui/components/common/LoadingSpinner';
import { ErrorMessage } from '@/ui/components/common/ErrorMessage';

interface DialogueViewProps {
  sessionId: string;
  mentorId: string;
}

export function DialogueView({ sessionId, mentorId }: DialogueViewProps) {
  const {
    dialogueHistory,
    currentMessage,
    isLoading,
    error,
    startDialogue,
    sendMessage,
  } = useDialogue(sessionId, mentorId);

  if (error) {
    return <ErrorMessage message={error} />;
  }

  return (
    <div className="dialogue-view">
      <MentorAvatar mentorId={mentorId} />
      
      <DialogueHistory messages={dialogueHistory} />
      
      {isLoading && <LoadingSpinner />}
      
      {currentMessage && (
        <div className="current-message">
          <p className="mentor-message">{currentMessage.mentor_message}</p>
        </div>
      )}
      
      {!isLoading && currentMessage && (
        <PlayerInput
          options={currentMessage.options}
          onSubmit={(input, choiceId) =>
            sendMessage(input, 'guided', choiceId)
          }
        />
      )}
      
      {!currentMessage && !isLoading && (
        <button onClick={() => startDialogue('first_meeting')}>
          Start Conversation
        </button>
      )}
    </div>
  );
}
```

---

## Backend Design

### Project Structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── dependencies.py
│   ├── api/
│   │   ├── __init__.py
│   │   ├── v1/
│   │   │   ├── __init__.py
│   │   │   ├── auth.py
│   │   │   ├── sessions.py
│   │   │   └── dialogue.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── auth_service.py
│   │   ├── session_service.py
│   │   ├── dialogue_service.py
│   │   └── llm_service.py
│   ├── models/
│   │   ├── __init__.py
│   │   ├── user.py
│   │   ├── session.py
│   │   └── dialogue.py
│   ├── database/
│   │   ├── __init__.py
│   │   ├── base.py
│   │   ├── session.py
│   │   └── repositories/
│   │       ├── __init__.py
│   │       ├── user_repo.py
│   │       ├── session_repo.py
│   │       └── dialogue_repo.py
│   └── utils/
│       ├── __init__.py
│       ├── security.py
│       └── validators.py
├── data/
│   └── mentors/
│       └── marcus.json
├── tests/
├── alembic/
├── requirements.txt
├── .env.example
├── Dockerfile
└── README.md
```

### Service Layer

#### DialogueService

```python
# app/services/dialogue_service.py

from typing import Optional
from app.services.llm_service import LLMService
from app.database.repositories.dialogue_repo import DialogueRepository
from app.database.repositories.session_repo import SessionRepository
from app.models.dialogue import DialogueContext, DialogueResponse

class DialogueService:
    def __init__(
        self,
        llm_service: LLMService,
        dialogue_repo: DialogueRepository,
        session_repo: SessionRepository
    ):
        self.llm_service = llm_service
        self.dialogue_repo = dialogue_repo
        self.session_repo = session_repo
    
    async def start_dialogue(
        self,
        session_id: str,
        mentor_id: str,
        context: str = "first_meeting"
    ) -> DialogueResponse:
        # Load session
        session = await self.session_repo.get(session_id)
        if not session:
            raise ValueError("Session not found")
        
        # Load dialogue history
        history = await self.dialogue_repo.get_history(session_id, mentor_id)
        
        # Build dialogue context
        dialogue_context = DialogueContext(
            session_id=session_id,
            mentor_id=mentor_id,
            conversation_history=history,
            context=context,
            current_sequence=len(history) + 1
        )
        
        # Generate initial dialogue
        response = await self.llm_service.generate_dialogue(
            mentor_id=mentor_id,
            player_input="",  # Initial greeting
            context=dialogue_context
        )
        
        # Save to database
        await self.dialogue_repo.save_message(
            session_id=session_id,
            mentor_id=mentor_id,
            mentor_message=response.mentor_message,
            player_input="",
            input_type="none",
            sequence_number=response.sequence_number,
            llm_metadata=response.metadata
        )
        
        # Update session
        game_state = session.game_state
        game_state["currentMentor"] = mentor_id
        game_state["dialogueState"]["currentSequence"] = response.sequence_number
        game_state["dialogueState"]["lastMentorMessage"] = response.mentor_message
        
        await self.session_repo.update(session_id, {"game_state": game_state})
        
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
        # Validate sequence
        session = await self.session_repo.get(session_id)
        current_sequence = session.game_state.get("dialogueState", {}).get("currentSequence", 0)
        
        if sequence_number != current_sequence:
            raise ValueError("Sequence mismatch")
        
        # Load dialogue history
        history = await self.dialogue_repo.get_history(session_id, mentor_id)
        
        # Build dialogue context
        dialogue_context = DialogueContext(
            session_id=session_id,
            mentor_id=mentor_id,
            conversation_history=history,
            context="continue",
            current_sequence=current_sequence + 1
        )
        
        # Generate response
        response = await self.llm_service.generate_dialogue(
            mentor_id=mentor_id,
            player_input=player_input,
            context=dialogue_context
        )
        
        # Save to database
        await self.dialogue_repo.save_message(
            session_id=session_id,
            mentor_id=mentor_id,
            mentor_message=response.mentor_message,
            player_input=player_input,
            input_type=input_type,
            choice_data={"choice_id": choice_id} if choice_id else None,
            sequence_number=response.sequence_number,
            llm_metadata=response.metadata
        )
        
        # Update session
        game_state = session.game_state
        game_state["dialogueState"]["currentSequence"] = response.sequence_number
        game_state["dialogueState"]["lastMentorMessage"] = response.mentor_message
        game_state["dialogueState"]["lastPlayerInput"] = player_input
        
        # Add choice to history
        if choice_id:
            game_state["choices"].append({
                "id": choice_id,
                "type": input_type,
                "choiceText": player_input,
                "timestamp": datetime.utcnow().isoformat(),
                "context": f"dialogue_with_{mentor_id}"
            })
        
        await self.session_repo.update(session_id, {"game_state": game_state})
        
        return response
```

---

## LLM Integration Design

### System Prompt Template

```python
# app/services/llm_service.py

MARCUS_SYSTEM_PROMPT = """You are Marcus, a Stoic philosopher in the world of ARTH.

CORE BELIEFS:
- Virtue is the only true good; vice the only true evil
- External events are "preferred indifferents"—neither good nor bad
- Focus only on what's in your control (judgments, responses)
- Accept fate (amor fati); what happens is what should happen
- Live according to nature and reason

PERSONALITY:
- Elderly, calm, and wise
- Speaks slowly and deliberately
- Uses Socratic questioning to guide, not lecture
- Shows compassion but maintains philosophical distance
- Occasionally shares personal stories of loss and acceptance

SPEECH PATTERNS:
- Vocabulary: virtue, control, nature, reason, acceptance, judgment, fate
- Tone: Calm, measured, thoughtful
- Question Style: Socratic - asks questions that make the player examine their reasoning
- Avoids: Direct answers, emotional manipulation, preaching

CONVERSATION GUIDELINES:
- Keep responses to 2-3 sentences for dialogue
- Ask questions rather than give direct answers
- Reference Stoic principles naturally, not didactically
- If player challenges you, respond philosophically, not defensively
- Show that you understand their struggle, but guide them to see what they control

CURRENT CONTEXT:
{context}

CONVERSATION HISTORY:
{conversation_history}

RESPOND AS MARCUS:"""
```

### LLM Service Implementation

```python
# app/services/llm_service.py

from openai import OpenAI
from typing import List, Optional
import json
import hashlib

class LLMService:
    def __init__(self, api_key: str, cache_enabled: bool = True):
        self.client = OpenAI(api_key=api_key)
        self.cache_enabled = cache_enabled
        self.cache = {}  # In-memory cache for Phase 1
    
    async def generate_dialogue(
        self,
        mentor_id: str,
        player_input: str,
        context: DialogueContext
    ) -> DialogueResponse:
        # Build system prompt
        system_prompt = self._build_system_prompt(mentor_id, context)
        
        # Build messages
        messages = self._build_messages(
            system_prompt,
            context.conversation_history,
            player_input
        )
        
        # Check cache
        cache_key = self._generate_cache_key(messages)
        if self.cache_enabled and cache_key in self.cache:
            cached_response = self.cache[cache_key]
            return DialogueResponse(
                mentor_message=cached_response["mentor_message"],
                options=cached_response["options"],
                sequence_number=context.current_sequence,
                metadata={
                    **cached_response["metadata"],
                    "cached": True
                }
            )
        
        # Call OpenAI
        try:
            response = await self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=messages,
                temperature=0.7,
                max_tokens=300,
                response_format={"type": "json_object"}  # Request JSON response
            )
            
            # Parse response
            content = json.loads(response.choices[0].message.content)
            
            # Validate response
            mentor_message = content.get("mentor_message", "")
            options = content.get("options", [])
            
            if not mentor_message:
                raise ValueError("Empty mentor message")
            
            # Build response
            dialogue_response = DialogueResponse(
                mentor_message=mentor_message,
                options=self._format_options(options),
                sequence_number=context.current_sequence,
                metadata={
                    "mentor_id": mentor_id,
                    "tokens_used": response.usage.total_tokens,
                    "cached": False,
                    "model": "gpt-4-turbo-preview"
                }
            )
            
            # Cache response
            if self.cache_enabled:
                self.cache[cache_key] = {
                    "mentor_message": mentor_message,
                    "options": options,
                    "metadata": dialogue_response.metadata
                }
            
            return dialogue_response
            
        except Exception as e:
            # Fallback to handcrafted response
            return self._get_fallback_response(mentor_id, context)
    
    def _build_system_prompt(self, mentor_id: str, context: DialogueContext) -> str:
        if mentor_id == "marcus":
            return MARCUS_SYSTEM_PROMPT.format(
                context=context.context,
                conversation_history=self._format_history(context.conversation_history)
            )
        raise ValueError(f"Unknown mentor: {mentor_id}")
    
    def _build_messages(
        self,
        system_prompt: str,
        history: List[Dict],
        player_input: str
    ) -> List[Dict]:
        messages = [{"role": "system", "content": system_prompt}]
        
        # Add history
        for entry in history[-5:]:  # Last 5 exchanges
            if entry.get("mentor_message"):
                messages.append({
                    "role": "assistant",
                    "content": entry["mentor_message"]
                })
            if entry.get("player_input"):
                messages.append({
                    "role": "user",
                    "content": entry["player_input"]
                })
        
        # Add current input
        if player_input:
            messages.append({"role": "user", "content": player_input})
        
        return messages
    
    def _generate_cache_key(self, messages: List[Dict]) -> str:
        key_string = json.dumps(messages, sort_keys=True)
        return hashlib.md5(key_string.encode()).hexdigest()
    
    def _format_options(self, options: List[Dict]) -> List[DialogueOption]:
        formatted = []
        for i, opt in enumerate(options[:4]):  # Max 4 options
            formatted.append(DialogueOption(
                id=f"opt_{i+1}",
                type="guided",
                text=opt.get("text", ""),
                description=opt.get("description", "")
            ))
        return formatted
    
    def _get_fallback_response(
        self,
        mentor_id: str,
        context: DialogueContext
    ) -> DialogueResponse:
        # Handcrafted fallback responses
        if mentor_id == "marcus":
            if context.context == "first_meeting":
                return DialogueResponse(
                    mentor_message="I notice you've been seeking something. Tell me, what brings you here?",
                    options=[
                        DialogueOption(
                            id="opt_1",
                            type="guided",
                            text="I'm searching for meaning in my life",
                            description="Share your existential search"
                        ),
                        DialogueOption(
                            id="opt_2",
                            type="guided",
                            text="I don't know why I'm here",
                            description="Express uncertainty"
                        )
                    ],
                    sequence_number=context.current_sequence,
                    metadata={"cached": False, "fallback": True}
                )
        # ... more fallbacks
```

---

## Data Models & Types

### TypeScript Types

```typescript
// src/types/game.ts

export interface GameStateData {
  currentMentor: string | null;
  dialogueState: {
    currentSequence: number;
    lastMentorMessage: string | null;
    lastPlayerInput: string | null;
  };
  choices: Choice[];
  relationships: Record<string, any>;
  philosophicalProfile: Record<string, any>;
  worldState: Record<string, any>;
}

export interface Choice {
  id: string;
  type: 'guided' | 'free_text';
  choiceText: string;
  timestamp: string;
  context: string;
}

export interface GameSession {
  id: string;
  session_name: string;
  game_state: GameStateData;
  current_mentor_id: string | null;
  created_at: string;
  updated_at: string;
  last_played_at: string;
}
```

```typescript
// src/types/dialogue.ts

export interface DialogueMessage {
  id: string;
  mentorMessage: string;
  playerInput: string | null;
  options: DialogueOption[];
  sequence: number;
  timestamp: string;
}

export interface DialogueOption {
  id: string;
  type: 'guided' | 'free_text';
  text: string;
  description?: string;
}

export interface DialogueResponse {
  dialogue_id: string;
  mentor_message: string;
  options: DialogueOption[];
  sequence_number: number;
  metadata: {
    mentor_id: string;
    tokens_used?: number;
    cached: boolean;
    response_time_ms?: number;
  };
}
```

### Python Models

```python
# app/models/session.py

from sqlalchemy import Column, String, DateTime, ForeignKey, JSON
from sqlalchemy.dialects.postgresql import UUID
from app.database.base import Base
import uuid

class GameSession(Base):
    __tablename__ = "game_sessions"
    
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    session_name = Column(String(100), nullable=False, default="New Game")
    game_state = Column(JSON, nullable=False, default={})
    current_mentor_id = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_played_at = Column(DateTime(timezone=True), server_default=func.now())
```

---

## UI/UX Specifications

### Design Principles

1. **Minimalist & Contemplative:** Clean interface that doesn't distract from dialogue
2. **Readable:** Large, clear text for dialogue
3. **Responsive:** Works on desktop and tablet
4. **Accessible:** WCAG 2.1 AA compliance

### Color Palette

```typescript
// src/ui/styles/theme.ts

export const theme = {
  colors: {
    primary: '#4A5568',      // Dark gray
    secondary: '#718096',    // Medium gray
    accent: '#2D3748',       // Darker gray
    background: '#F7FAFC',   // Light gray
    surface: '#FFFFFF',      // White
    text: {
      primary: '#1A202C',    // Almost black
      secondary: '#4A5568',  // Gray
      muted: '#718096',      // Light gray
    },
    border: '#E2E8F0',       // Light border
    error: '#E53E3E',        // Red
    success: '#38A169',      // Green
  },
  spacing: {
    xs: '0.25rem',
    sm: '0.5rem',
    md: '1rem',
    lg: '1.5rem',
    xl: '2rem',
  },
  typography: {
    fontFamily: {
      body: '"Inter", system-ui, sans-serif',
      heading: '"Inter", system-ui, sans-serif',
    },
    fontSize: {
      xs: '0.75rem',
      sm: '0.875rem',
      base: '1rem',
      lg: '1.125rem',
      xl: '1.25rem',
      '2xl': '1.5rem',
      '3xl': '1.875rem',
    },
  },
};
```

### Component Specifications

#### DialogueView Layout

```
┌─────────────────────────────────────┐
│  [Mentor Avatar]                    │
│                                     │
│  ┌───────────────────────────────┐ │
│  │ Dialogue History (scrollable)  │ │
│  │                                │ │
│  │ Marcus: "I notice you've..."  │ │
│  │ You: "I'm searching for..."    │ │
│  │                                │ │
│  └───────────────────────────────┘ │
│                                     │
│  ┌───────────────────────────────┐ │
│  │ Current Message               │ │
│  │                               │ │
│  │ "The search for meaning..."   │ │
│  └───────────────────────────────┘ │
│                                     │
│  ┌───────────────────────────────┐ │
│  │ Choice Options                │ │
│  │ [Option 1] [Option 2] [Option 3]│
│  └───────────────────────────────┘ │
└─────────────────────────────────────┘
```

### Responsive Breakpoints

- **Mobile:** < 768px
- **Tablet:** 768px - 1024px
- **Desktop:** > 1024px

---

## Content Specifications

### Marcus Mentor Data

```json
// data/mentors/marcus.json

{
  "id": "marcus",
  "name": "Marcus",
  "philosophy": "stoicism",
  "title": "The Stoic Elder",
  "description": "Lost everything, found peace",
  "traits": ["elder", "peaceful", "wise", "calm"],
  "core_beliefs": [
    "Virtue is the only true good",
    "Focus on what you control",
    "Accept fate with equanimity",
    "Live according to nature and reason"
  ],
  "speech_patterns": {
    "vocabulary": ["virtue", "control", "nature", "reason", "acceptance", "judgment", "fate"],
    "tone": "calm",
    "question_style": "socratic",
    "sentence_length": "medium",
    "formality": "moderate"
  },
  "personality": {
    "openness": 0.8,
    "conscientiousness": 0.9,
    "extraversion": 0.4,
    "agreeableness": 0.7,
    "neuroticism": 0.2
  }
}
```

### Narrative Flow

1. **Introduction (The Disruption)**
   - Player experiences a moment of existential questioning
   - Brief text describing the feeling of emptiness
   - Option to begin the search

2. **First Meeting with Marcus**
   - Player arrives at a quiet place
   - Marcus notices the player's search
   - Initial greeting dialogue

3. **Dialogue Exchanges (5-7)**
   - Marcus asks about the player's search
   - Player responds (guided choices)
   - Marcus provides Stoic perspective
   - Builds to a small dilemma

4. **Choice Moment**
   - Player faces a small decision
   - Choice affects Marcus's response
   - Reflection on the choice

5. **Conclusion**
   - Marcus offers to continue the conversation
   - Player can save and return later
   - Transition to future phases

---

## Error Handling

### Frontend Error Handling

```typescript
// src/services/api/client.ts

export class APIError extends Error {
  constructor(
    public status: number,
    public message: string,
    public data?: any
  ) {
    super(message);
    this.name = 'APIError';
  }
}

export async function apiRequest<T>(
  url: string,
  options: RequestInit = {}
): Promise<T> {
  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    });

    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}));
      throw new APIError(
        response.status,
        errorData.message || response.statusText,
        errorData
      );
    }

    return await response.json();
  } catch (error) {
    if (error instanceof APIError) {
      throw error;
    }
    throw new APIError(500, 'Network error', error);
  }
}
```

### Backend Error Handling

```python
# app/main.py

from fastapi import FastAPI, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

app = FastAPI()

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request, exc):
    return JSONResponse(
        status_code=422,
        content={"detail": exc.errors(), "message": "Validation error"}
    )

@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={"message": str(exc)}
    )
```

---

## Security Design

### Authentication Security

- **Password Hashing:** bcrypt with salt rounds = 12
- **JWT Tokens:** HS256 algorithm, 24-hour expiration
- **Token Storage:** httpOnly cookies (preferred) or localStorage
- **CORS:** Configured for specific origins

### API Security

- **Rate Limiting:** 100 requests/minute per IP
- **Input Validation:** Pydantic models for all inputs
- **SQL Injection:** SQLAlchemy ORM prevents injection
- **XSS Prevention:** React auto-escaping

### Data Security

- **Encryption at Rest:** Database encryption (PostgreSQL)
- **Encryption in Transit:** HTTPS only
- **Sensitive Data:** Passwords never logged

---

## Testing Specifications

### Unit Tests

**Frontend:**
- GameState class methods
- DialogueEngine logic
- API client functions
- Utility functions

**Backend:**
- Service layer methods
- Repository methods
- LLM service (mocked)
- Validation functions

### Integration Tests

- Full authentication flow
- Session create/load/save cycle
- Dialogue start → respond → history flow
- Error handling paths

### E2E Tests

- User registration → login → create session → dialogue → save
- Load session → continue dialogue
- Error scenarios (network errors, invalid inputs)

### Test Coverage Goals

- **Unit Tests:** 70% coverage
- **Integration Tests:** Critical paths covered
- **E2E Tests:** Main user flows

---

## Deployment Specifications

### Development Environment

```yaml
# docker-compose.yml

version: '3.8'

services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - DATABASE_URL=postgresql://arth:arth@db:5432/arth
      - REDIS_URL=redis://redis:6379
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    depends_on:
      - db
    volumes:
      - ./backend:/app

  db:
    image: postgres:15
    environment:
      - POSTGRES_DB=arth
      - POSTGRES_USER=arth
      - POSTGRES_PASSWORD=arth
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:
```

### Environment Variables

**Backend (.env):**
```
DATABASE_URL=postgresql://user:pass@localhost:5432/arth
REDIS_URL=redis://localhost:6379
OPENAI_API_KEY=sk-...
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
JWT_EXPIRATION_HOURS=24
CORS_ORIGINS=http://localhost:3000
```

**Frontend (.env):**
```
VITE_API_URL=http://localhost:8000
```

---

## Conclusion

This design specification provides the detailed technical blueprint for Phase 1 implementation. All components, APIs, data models, and integration points are specified to enable development to begin immediately.

**Next Steps:**
1. Review and approve this specification
2. Set up development environment
3. Initialize project repositories
4. Begin Week 1 implementation tasks

---

**Document Version:** 1.0  
**Last Updated:** November 2025  
**Status:** Ready for Implementation

