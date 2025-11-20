# ARTH Phase 3 API Documentation

## Overview

Phase 3 introduces new API endpoints for regions, world state, and time management. All endpoints require authentication via Bearer token.

## Base URL

```
/api/v1
```

## Authentication

All endpoints require authentication. Include the Bearer token in the Authorization header:

```
Authorization: Bearer <token>
```

## Regions API

### List All Regions

Get a list of all available regions.

**Endpoint:** `GET /regions`

**Response:**
```json
[
  {
    "id": "mountain_monasteries",
    "name": "Mountain Monasteries",
    "description": "Ancient temples...",
    "philosophy": "buddhism",
    "mentor_id": "kenji",
    "locations": [...]
  }
]
```

### Get Region Details

Get detailed information about a specific region.

**Endpoint:** `GET /regions/{region_id}`

**Response:**
```json
{
  "id": "mountain_monasteries",
  "name": "Mountain Monasteries",
  "description": "...",
  "philosophy": "buddhism",
  "locations": [...]
}
```

### Get Current Region

Get the current region for a session.

**Endpoint:** `GET /regions/session/{session_id}/current`

**Response:**
```json
{
  "region_id": "mountain_monasteries",
  "region": {
    "id": "mountain_monasteries",
    "name": "Mountain Monasteries",
    ...
  }
}
```

### Travel to Region

Travel to a different region (costs 1 attention point).

**Endpoint:** `POST /regions/session/{session_id}/travel`

**Request Body:**
```json
{
  "region_id": "mountain_monasteries"
}
```

**Response:**
```json
{
  "success": true,
  "new_region_id": "mountain_monasteries",
  "attention_cost": 1,
  "remaining_points": 4
}
```

### Get Region State

Get the state of a region for a session.

**Endpoint:** `GET /regions/session/{session_id}/region-state/{region_id}`

**Response:**
```json
{
  "region_id": "mountain_monasteries",
  "region_state": {
    "mood": "peaceful",
    "visitor_count": 1
  },
  "visual_changes": [
    {
      "id": "vc_1",
      "description": "A new path has appeared",
      "visual_indicator": "new_path",
      "timestamp": "2024-01-01T12:00:00Z"
    }
  ],
  "created_at": "2024-01-01T12:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

## World State API

### Get World State

Get the global world state for a session.

**Endpoint:** `GET /world-state/{session_id}`

**Response:**
```json
{
  "session_id": "uuid",
  "global_state": {
    "mountain_monasteries": {
      "help_given": true,
      "help_count": 2
    }
  },
  "consequence_queue": [],
  "created_at": "2024-01-01T12:00:00Z",
  "updated_at": "2024-01-01T12:00:00Z"
}
```

### Update World State

Update world state with consequences.

**Endpoint:** `POST /world-state/{session_id}/update`

**Request Body:**
```json
{
  "trigger": "player_choice",
  "consequences": [
    {
      "id": "cons_1",
      "type": "immediate",
      "trigger": "player_choice",
      "effects": [
        {
          "region_id": "mountain_monasteries",
          "changes": {
            "help_given": true
          }
        }
      ]
    }
  ]
}
```

**Response:**
```json
{
  "session_id": "uuid",
  "global_state": {...},
  "consequence_queue": [...],
  "updated_at": "2024-01-01T12:00:00Z"
}
```

### Process Consequence Queue

Process scheduled consequences that are ready.

**Endpoint:** `POST /world-state/{session_id}/process-queue`

**Response:**
```json
{
  "session_id": "uuid",
  "global_state": {...},
  "consequence_queue": [...],
  "processed_count": 2
}
```

## Time Management API

### Get Time Status

Get current time allocation status.

**Endpoint:** `GET /time/{session_id}/status`

**Response:**
```json
{
  "allocation_date": "2024-01-01",
  "total_attention_points": 5,
  "used_attention_points": 2,
  "remaining_points": 3,
  "activities": [
    {
      "id": "act_1",
      "type": "dialogue",
      "cost": 1,
      "region_id": "mountain_monasteries",
      "mentor_id": "kenji",
      "timestamp": "2024-01-01T12:00:00Z"
    }
  ]
}
```

### Allocate Activity

Allocate attention points to an activity.

**Endpoint:** `POST /time/{session_id}/allocate`

**Request Body:**
```json
{
  "activity_type": "dialogue",
  "cost": 1,
  "region_id": "mountain_monasteries",
  "mentor_id": "kenji"
}
```

**Response:**
```json
{
  "allocation_date": "2024-01-01",
  "total_attention_points": 5,
  "used_attention_points": 3,
  "remaining_points": 2,
  "activities": [...]
}
```

### Reset Day

Reset attention points for a new day (admin function).

**Endpoint:** `POST /time/{session_id}/reset`

**Response:**
```json
{
  "allocation_date": "2024-01-02",
  "total_attention_points": 5,
  "used_attention_points": 0,
  "remaining_points": 5,
  "activities": []
}
```

## Error Responses

All endpoints may return the following error responses:

### 400 Bad Request
```json
{
  "detail": "Insufficient attention points for travel"
}
```

### 401 Unauthorized
```json
{
  "detail": "Not authenticated"
}
```

### 404 Not Found
```json
{
  "detail": "Session not found"
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error"
}
```

