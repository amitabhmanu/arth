# Phase 3 Architecture

## Overview

Phase 3 adds spatial context, world state tracking, and time management to ARTH. This document describes the architectural changes and design decisions.

## System Architecture

### New Components

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (React)                      │
├─────────────────────────────────────────────────────────┤
│  RegionManager  │  WorldStateManager  │  TimeManager    │
│  RegionStore    │  WorldStateStore    │  TimeStore      │
│  Region UI      │  WorldState UI     │  Time UI        │
└─────────────────────────────────────────────────────────┘
                          │
                          │ HTTP/REST
                          │
┌─────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                     │
├─────────────────────────────────────────────────────────┤
│  RegionService  │  WorldStateService │  TimeService     │
│  ConsequenceService                                      │
│  RegionRepo     │  WorldStateRepo    │  TimeRepo        │
└─────────────────────────────────────────────────────────┘
                          │
                          │ SQLAlchemy
                          │
┌─────────────────────────────────────────────────────────┐
│                    Database (PostgreSQL)                  │
├─────────────────────────────────────────────────────────┤
│  world_states   │  region_states     │  time_allocations│
│  location_states│  state_history                         │
└─────────────────────────────────────────────────────────┘
```

## Data Flow

### Region Navigation

1. User clicks "Regions" → Frontend loads region list
2. User selects region → Frontend shows region details
3. User clicks "Travel" → Frontend calls `/regions/session/{id}/travel`
4. Backend:
   - Checks attention points
   - Updates session `current_region_id`
   - Creates/updates region state
   - Deducts attention points
5. Frontend updates UI with new region

### Consequence Application

1. User makes choice → Dialogue service processes
2. ConsequenceService calculates consequences
3. Immediate consequences applied:
   - WorldStateService updates global state
   - RegionService updates region state
4. Delayed consequences queued:
   - Added to consequence_queue
   - Scheduled for future processing
5. Frontend receives consequence data
6. ConsequenceFeedback component displays changes

### Time Management

1. User performs activity → Frontend calls `/time/{id}/allocate`
2. TimeService:
   - Checks remaining points
   - Creates activity record
   - Updates allocation
3. Frontend updates attention points display
4. If insufficient points, activity blocked

## Database Schema

### New Tables

#### world_states
- `id` (UUID, PK)
- `session_id` (UUID, FK)
- `global_state` (JSONB)
- `consequence_queue` (JSONB)
- `created_at`, `updated_at`

#### region_states
- `id` (UUID, PK)
- `session_id` (UUID, FK)
- `region_id` (String)
- `region_state` (JSONB)
- `visual_changes` (JSONB)
- `created_at`, `updated_at`

#### location_states
- `id` (UUID, PK)
- `region_state_id` (UUID, FK)
- `location_id` (String)
- `location_state` (JSONB)
- `created_at`, `updated_at`

#### time_allocations
- `id` (UUID, PK)
- `session_id` (UUID, FK)
- `allocation_date` (Date)
- `total_attention_points` (Integer)
- `used_attention_points` (Integer)
- `activities` (JSONB)
- `created_at`, `updated_at`

#### state_history
- `id` (UUID, PK)
- `world_state_id` (UUID, FK)
- `change_type` (String)
- `change_data` (JSONB)
- `timestamp` (DateTime)

## Service Layer

### RegionService

**Responsibilities:**
- Load region data from JSON files
- Manage region states
- Handle location visits
- Track visual changes

**Key Methods:**
- `get_region_state(session_id, region_id)`
- `update_region_state(session_id, region_id, changes, visual_change)`
- `visit_location(session_id, region_id, location_id)`

### WorldStateService

**Responsibilities:**
- Manage global world state
- Process consequence queue
- Track state history
- Apply consequences

**Key Methods:**
- `get_world_state(session_id)`
- `update_world_state(session_id, consequences)`
- `process_consequence_queue(session_id)`

### TimeService

**Responsibilities:**
- Manage attention points
- Track activities
- Handle day resets
- Validate activity costs

**Key Methods:**
- `get_time_allocation(session_id)`
- `allocate_activity(session_id, activity_type, cost, region_id, mentor_id)`
- `check_can_perform_activity(session_id, cost)`
- `reset_day(session_id)`

### ConsequenceService

**Responsibilities:**
- Calculate consequences from choices
- Determine consequence types
- Apply consequences
- Schedule delayed consequences

**Key Methods:**
- `calculate_consequences(session_id, choice_id, choice_text, context)`
- `apply_consequences(session_id, consequences)`

## Frontend Architecture

### State Management

**Zustand Stores:**
- `regionStore`: Region data, current region, navigation
- `worldStateStore`: Global state, consequence queue
- `timeStore`: Time allocation, attention points

**Core Managers:**
- `RegionManager`: Client-side region logic
- `WorldStateManager`: Client-side world state logic
- `TimeManager`: Client-side time management logic

### Component Hierarchy

```
App
├── GameScreen
│   ├── RegionHeader
│   ├── AttentionPointsDisplay
│   ├── ConsequenceFeedback
│   └── DialogueView
├── RegionSelectionScreen
│   ├── RegionMap
│   │   └── RegionCard[]
│   └── RegionView
├── TimeManagementScreen
│   ├── AttentionPointsDisplay
│   ├── TimeAllocationView
│   └── ActivityCostIndicator[]
└── WorldStateScreen
    └── WorldStateView
```

## API Design

### RESTful Endpoints

**Regions:**
- `GET /regions` - List all regions
- `GET /regions/{id}` - Get region details
- `GET /regions/session/{id}/current` - Get current region
- `POST /regions/session/{id}/travel` - Travel to region
- `GET /regions/session/{id}/region-state/{region_id}` - Get region state

**World State:**
- `GET /world-state/{id}` - Get world state
- `POST /world-state/{id}/update` - Update with consequences
- `POST /world-state/{id}/process-queue` - Process queue

**Time:**
- `GET /time/{id}/status` - Get time allocation
- `POST /time/{id}/allocate` - Allocate activity
- `POST /time/{id}/reset` - Reset day

## Integration Points

### Dialogue Service Integration

Dialogue service now:
- Fetches region context
- Fetches world state context
- Passes context to LLM service
- Applies consequences after choices

### LLM Service Integration

LLM service now:
- Receives region context
- Receives world state context
- Incorporates context into system prompts
- Generates region-aware responses

## Performance Considerations

### Caching

- Region data cached in memory (loaded from JSON)
- World state cached in store
- Time allocation cached in store

### Optimization

- Lazy loading of region states
- Batch processing of consequences
- Debounced state updates

## Security

### Validation

- Session ownership verification
- Attention point validation
- Region ID validation
- Consequence data validation

### Authorization

- All endpoints require authentication
- Session ownership checks (TODO: implement)
- User-scoped data access

## Future Enhancements

1. **Location-Specific Consequences:** Consequences tied to specific locations
2. **Regional Events:** Time-based events in regions
3. **Cross-Region Travel:** More complex travel mechanics
4. **Time Compression:** Fast-forward through inactive periods
5. **Consequence Visualization:** Better visual representation of changes

