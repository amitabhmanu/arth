# Phase 5 Test Suite

This document describes the comprehensive test suite for Phase 5 systems.

## Test Structure

### Unit Tests (`tests/unit/`)

1. **`test_legacy_service.py`**
   - Tests legacy persistence calculation
   - Tests legacy item creation
   - Tests mutation simulation
   - Tests impact tracking

2. **`test_creation_service.py`**
   - Tests creation management
   - Tests impact calculation
   - Tests release mechanics
   - Tests creation types validation

3. **`test_lens_service.py`**
   - Tests lens switching
   - Tests lens filtering on dialogue options
   - Tests lens history tracking
   - Tests invalid lens handling

4. **`test_npc_service.py`**
   - Tests NPC creation
   - Tests NPC-to-NPC dialogue simulation
   - Tests relationship network tracking
   - Tests NPC state management

5. **`test_questline_service.py`**
   - Tests questline retrieval
   - Tests mentor questlines
   - Tests regional questlines
   - Tests multi-mentor questlines
   - Tests questline beat management

### Integration Tests (`tests/integration/`)

1. **`test_legacy_system.py`**
   - Full API flow for legacy system
   - Create legacy items
   - Get legacy items
   - Calculate mutations
   - Get impact summaries

2. **`test_creation_system.py`**
   - Full API flow for creation system
   - Create creations
   - Get creations
   - Release creations
   - Get creation impact

3. **`test_lens_system.py`**
   - Full API flow for lens system
   - Get available lenses
   - Get/set active lens
   - Get lens history
   - Invalid lens handling

4. **`test_npc_system.py`**
   - Full API flow for NPC system
   - Create NPCs
   - Get NPCs
   - Simulate NPC dialogue
   - Get relationship networks

5. **`test_questline_system.py`**
   - Full API flow for questline system
   - Get available questlines
   - Get mentor questlines
   - Get regional questlines
   - Get multi-mentor questlines
   - Get questline beats

## Running Tests

### Run all tests:
```bash
cd backend
pytest tests/ -v
```

### Run only Phase 5 unit tests:
```bash
pytest tests/unit/test_legacy_service.py tests/unit/test_creation_service.py tests/unit/test_lens_service.py tests/unit/test_npc_service.py tests/unit/test_questline_service.py -v
```

### Run only Phase 5 integration tests:
```bash
pytest tests/integration/test_legacy_system.py tests/integration/test_creation_system.py tests/integration/test_lens_system.py tests/integration/test_npc_system.py tests/integration/test_questline_system.py -v
```

### Run specific test file:
```bash
pytest tests/unit/test_legacy_service.py -v
```

### Run with coverage:
```bash
pytest tests/ --cov=app --cov-report=html
```

## Test Coverage

All Phase 5 systems have comprehensive test coverage:
- ✅ Legacy system: Unit + Integration
- ✅ Creation system: Unit + Integration
- ✅ Lens switching: Unit + Integration
- ✅ NPC interactions: Unit + Integration
- ✅ Questline system: Unit + Integration

## Notes

- All tests use in-memory SQLite database for fast execution
- Tests are isolated and can run in parallel
- Mock LLM service is used where appropriate to avoid API calls
- All async tests use `pytest-asyncio` fixtures

