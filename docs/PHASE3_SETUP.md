# Phase 3 Setup Guide

## Overview

This guide covers setting up and running ARTH Phase 3, which includes regions, world state, and time management features.

## Prerequisites

- Python 3.9+
- Node.js 18+
- PostgreSQL 12+
- Redis (optional, for caching)

## Backend Setup

### 1. Database Migration

Run the Phase 3 migration to create new tables:

```bash
cd backend
alembic upgrade head
```

This creates:
- `world_states` table
- `region_states` table
- `location_states` table
- `time_allocations` table
- `state_history` table
- Adds `current_region_id` to `game_sessions`

### 2. Environment Variables

Ensure your `.env` file includes:

```env
DATABASE_URL=postgresql://user:password@localhost/arth
OPENAI_API_KEY=your_key_here
REDIS_URL=redis://localhost:6379 (optional)
```

### 3. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 4. Run Backend

```bash
uvicorn app.main:app --reload
```

Backend runs on `http://localhost:8000`

## Frontend Setup

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Environment Variables

Create `.env` file:

```env
VITE_API_BASE_URL=http://localhost:8000
```

### 3. Run Frontend

```bash
npm run dev
```

Frontend runs on `http://localhost:5173`

## Content Files

Phase 3 requires region and consequence definition files:

### Regions

Located in `backend/data/regions/`:
- `mountain_monasteries.json`
- `coastal_cities.json`
- `open_grasslands.json`

### Consequences

Located in `backend/data/consequences/`:
- `immediate.json`
- `short_term.json`
- `long_term.json`
- `ripple_effects.json`

These files are automatically loaded by the backend.

## Testing

### Backend Tests

```bash
cd backend
pytest tests/unit/test_world_state_service.py
pytest tests/unit/test_region_service.py
pytest tests/unit/test_time_service.py
pytest tests/integration/test_region_endpoints.py
```

### Frontend Tests

```bash
cd frontend
npm run test
```

### E2E Tests

```bash
cd frontend
npx playwright test
```

## Verification

### Check Backend

1. Start backend server
2. Visit `http://localhost:8000/docs`
3. Test endpoints:
   - `GET /api/v1/regions` - Should return list of regions
   - `GET /api/v1/world-state/{session_id}` - Should return world state
   - `GET /api/v1/time/{session_id}/status` - Should return time allocation

### Check Frontend

1. Start frontend server
2. Login/Register
3. Create a session
4. Navigate to:
   - Region Selection screen
   - Time Management screen
   - World State screen

## Troubleshooting

### Database Issues

If migration fails:
```bash
alembic downgrade -1
alembic upgrade head
```

### API Errors

Check:
- Database connection
- Environment variables
- Content files exist in correct locations

### Frontend Errors

Check:
- API base URL is correct
- Backend is running
- CORS is configured on backend

## Next Steps

After setup:
1. Review [Regions Guide](./REGIONS_GUIDE.md)
2. Review [Consequences Guide](./CONSEQUENCES_GUIDE.md)
3. Review [Time Management Guide](./TIME_MANAGEMENT_GUIDE.md)
4. Review [API Documentation](./API_PHASE3.md)

