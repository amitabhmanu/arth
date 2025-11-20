# Philosophical Challenges Test Suite

This document describes the test suite for the philosophical challenges (investigations) system.

## Test Files

### Backend Tests

#### Unit Tests

1. **`test_investigation_service.py`**
   - Tests for `InvestigationService` core functionality
   - Covers:
     - Getting investigation definitions
     - Checking discovery triggers (region, observations, relationships)
     - Discovering investigations
     - Getting available/discovered investigations
     - Progressing investigations
     - Getting mentor perspectives

2. **`test_synthesis_service.py`** (updated)
   - Added tests for paradox crisis triggers
   - Tests:
     - `test_check_paradox_crisis_trigger` - Tests triggering paradox-based synthesis crises
     - `test_check_paradox_crisis_trigger_insufficient_relationships` - Tests that crises don't trigger without sufficient relationships

#### Integration Tests

1. **`test_investigation_endpoints.py`**
   - Tests for all investigation API endpoints
   - Covers:
     - GET `/api/v1/investigations/{session_id}/available`
     - GET `/api/v1/investigations/{session_id}/discovered`
     - POST `/api/v1/investigations/{session_id}/discover`
     - GET `/api/v1/investigations/{session_id}/{investigation_id}`
     - POST `/api/v1/investigations/{session_id}/{investigation_id}/progress`
     - GET `/api/v1/investigations/{session_id}/{investigation_id}/mentor-perspectives`

2. **`test_investigation_integration.py`**
   - Tests integration with other systems:
     - Journal entry generation on discovery
     - Investigation context in dialogue
     - Paradox crisis triggers after investigation completion

### Frontend Tests

1. **`InvestigationEngine.test.ts`**
   - Tests for `InvestigationEngine` core logic
   - Covers:
     - Discovery trigger checking
     - Investigation response processing
     - Mentor perspective retrieval
     - Investigation completion checking
     - Progress percentage calculation

2. **`investigationStore.test.ts`**
   - Tests for Zustand investigation store
   - Covers:
     - Loading available/discovered investigations
     - Discovering investigations
     - Progressing investigations
     - Setting active investigation
     - Store reset

## Running Tests

### Backend Tests

```bash
# Run all investigation tests
pytest backend/tests/unit/test_investigation_service.py
pytest backend/tests/integration/test_investigation_endpoints.py
pytest backend/tests/integration/test_investigation_integration.py

# Run with coverage
pytest --cov=app.services.investigation_service --cov=app.api.v1.investigations backend/tests/
```

### Frontend Tests

```bash
# Run investigation tests
npm test InvestigationEngine
npm test investigationStore

# Run with coverage
npm test -- --coverage
```

## Test Coverage

### Backend Coverage Goals
- InvestigationService: 90%+
- Investigation API endpoints: 85%+
- Integration points: 80%+

### Frontend Coverage Goals
- InvestigationEngine: 95%+
- InvestigationStore: 90%+

## Key Test Scenarios

1. **Discovery Flow**
   - Region-based discovery
   - Observation keyword matching
   - Relationship level requirements
   - Prerequisite investigations

2. **Investigation Progression**
   - Stage advancement
   - Player response handling
   - Mentor perspective tracking
   - Completion detection

3. **Integration Points**
   - Journal entry auto-generation
   - Dialogue context inclusion
   - Synthesis crisis triggers
   - Mentor perspective display

4. **Error Handling**
   - Invalid investigation IDs
   - Missing investigation definitions
   - Network errors
   - Invalid stage progression

## Notes

- Tests use mocked LLM services to avoid API costs
- Database tests use in-memory SQLite
- Frontend tests use Vitest with mocked API clients
- Integration tests require test database setup

