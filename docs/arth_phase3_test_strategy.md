# ARTH Phase 3 - Test Strategy Document

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Testing Strategy for Phase 3 - Regions, World State & Consequences

---

## Table of Contents

1. [Overview](#overview)
2. [Testing Pyramid](#testing-pyramid)
3. [Testing Tools & Setup](#testing-tools--setup)
4. [Unit Testing](#unit-testing)
5. [Integration Testing](#integration-testing)
6. [E2E Testing with Playwright](#e2e-testing-with-playwright)
7. [LLM Mocking Strategy](#llm-mocking-strategy)
8. [Test Data Management](#test-data-management)
9. [Performance Testing](#performance-testing)
10. [Accessibility Testing](#accessibility-testing)
11. [CI/CD Integration](#cicd-integration)
12. [Test Coverage Goals](#test-coverage-goals)
13. [Phase 3 Test Scenarios](#phase-3-test-scenarios)

---

## Overview

### Testing Philosophy

- **Test Early, Test Often:** Tests written alongside code
- **Test Real User Flows:** E2E tests mirror actual user journeys
- **Fast Feedback:** Unit tests run in milliseconds
- **Reliable CI:** Tests must pass consistently in CI/CD
- **Maintainable:** Tests are as important as production code
- **Relationship Testing:** Comprehensive testing of relationship progression and impact (Phase 2)
- **Multi-Mentor Testing:** Ensure mentor distinctiveness and cross-mentor interactions (Phase 2)
- **Region Testing:** Comprehensive testing of region navigation and state management (Phase 3)
- **World State Testing:** Ensure consequences propagate correctly and persist (Phase 3)
- **Time Management Testing:** Verify attention point allocation and constraints work correctly (Phase 3)

### Testing Goals for Phase 3

- ✅ **70% code coverage** (unit + integration) - maintained from Phase 2
- ✅ **All critical user flows** covered by E2E tests, including region navigation and world state flows
- ✅ **Zero flaky tests** in CI/CD
- ✅ **Fast test execution** (< 10 minutes for full suite - slightly increased due to more features)
- ✅ **LLM responses mocked** for reliable testing
- ✅ **Region system** fully tested (navigation, state management, location tracking)
- ✅ **World state system** fully tested (consequence calculation, propagation, persistence)
- ✅ **Time management system** fully tested (allocation, constraints, reset)
- ✅ **Consequence system** fully tested (immediate, short-term, long-term, ripple effects)
- ✅ **Visual change tracking** tested (change indicators, history, comparison)

### Phase 3 Testing Focus Areas

**New Systems to Test:**
1. **Region System**
   - Region navigation and travel
   - Location selection and tracking
   - Region state management
   - Visual change indicators
   - Region-specific context in dialogue

2. **World State System**
   - Global state tracking
   - Consequence queue management
   - State persistence across sessions
   - State history tracking
   - Region state updates

3. **Time Management System**
   - Attention point allocation
   - Activity cost calculation
   - Daily reset mechanism
   - Constraint enforcement
   - Activity logging

4. **Consequence System**
   - Immediate consequence application
   - Short-term consequence scheduling
   - Long-term consequence scheduling
   - Ripple effect propagation
   - Consequence calculation logic

5. **Visual Change Tracking**
   - Change indicator display
   - Change history recording
   - Before/after comparison
   - Region change visualization

**Enhanced Systems:**
1. **Dialogue System** - Now region-aware and world state-aware
2. **Game State** - Now includes regions, world state, and time allocation
3. **UI Components** - New region, world state, and time management components
4. **Navigation** - Enhanced with region selection and travel

---

## Testing Pyramid

```mermaid
graph TD
    A[E2E Tests<br/>~20 tests<br/>Playwright] --> B[Integration Tests<br/>~70 tests<br/>pytest/FastAPI TestClient]
    B --> C[Unit Tests<br/>~400 tests<br/>Vitest/pytest]
    
    style A fill:#FFB6C1
    style B fill:#87CEEB
    style C fill:#90EE90
```

### Test Distribution

- **Unit Tests (75%):** Fast, isolated, test individual functions/classes
  - WorldStateManager: ~45 tests
  - RegionManager: ~40 tests
  - TimeManager: ~35 tests
  - ConsequenceCalculator: ~30 tests
  - Enhanced GameState: ~25 tests
  - UI Components: ~60 tests (new region/time components)
  - Backend Services: ~80 tests (new world state/region/time services)
  - Backend Models: ~40 tests (new region/world state/time models)
  - Utilities: ~45 tests

- **Integration Tests (20%):** Test API endpoints, database interactions
  - Region endpoints: ~12 tests
  - World state endpoints: ~10 tests
  - Time management endpoints: ~8 tests
  - Enhanced dialogue endpoints: ~15 tests (with region context)
  - Consequence endpoints: ~8 tests
  - Region navigation flows: ~6 tests
  - World state persistence: ~6 tests
  - Time allocation flows: ~5 tests

- **E2E Tests (5%):** Test complete user flows end-to-end
  - Region navigation journey: ~4 tests
  - World state change flows: ~4 tests
  - Time management flows: ~3 tests
  - Consequence propagation: ~3 tests
  - Multi-region journey: ~3 tests
  - Returning to changed regions: ~3 tests

### Test Count Comparison

| Test Type | Phase 2 | Phase 3 | Increase |
|-----------|---------|---------|----------|
| Unit Tests | ~300 | ~400 | +100 |
| Integration Tests | ~50 | ~70 | +20 |
| E2E Tests | ~15 | ~20 | +5 |
| **Total** | **~365** | **~490** | **+125** |

---

## Testing Tools & Setup

### Frontend Testing Stack

```json
{
  "devDependencies": {
    "vitest": "^1.0.0",
    "@testing-library/react": "^14.0.0",
    "@testing-library/jest-dom": "^6.0.0",
    "@testing-library/user-event": "^14.0.0",
    "@playwright/test": "^1.40.0",
    "msw": "^2.0.0"
  }
}
```

**No changes from Phase 2** - same testing stack

### Backend Testing Stack

```txt
pytest==7.4.0
pytest-asyncio==0.21.0
pytest-cov==4.1.0
httpx==0.25.0
faker==20.0.0
factory-boy==3.3.0
```

**No changes from Phase 2** - same testing stack

### Test Environment Setup

```bash
# Frontend test setup (unchanged)
npm install -D vitest @testing-library/react @playwright/test

# Backend test setup (unchanged)
pip install pytest pytest-asyncio pytest-cov httpx faker factory-boy

# Playwright browser installation
npx playwright install
```

### New Test Fixtures for Phase 3

**Region Test Data:**
- Mock region objects (Mountain Monasteries, Coastal Cities, Open Grasslands)
- Test region state scenarios
- Location data for each region
- Visual change examples

**World State Test Data:**
- Mock world state objects
- Consequence queue examples
- State history samples
- Global state variations

**Time Management Test Data:**
- Mock time allocation objects
- Activity examples
- Edge cases (0 points, max points, reset scenarios)

**Consequence Test Data:**
- Immediate consequence examples
- Short-term consequence examples (scheduled)
- Long-term consequence examples (scheduled)
- Ripple effect scenarios

---

## Unit Testing

### Frontend Unit Tests

**Test Framework:** Vitest  
**Location:** `frontend/src/**/*.test.ts` or `frontend/src/**/*.test.tsx`

#### Example: WorldStateManager Tests

```typescript
// frontend/src/core/worldState/WorldStateManager.test.ts

import { describe, it, expect, beforeEach } from 'vitest';
import { WorldStateManager } from './WorldStateManager';

describe('WorldStateManager', () => {
  let manager: WorldStateManager;

  beforeEach(() => {
    manager = new WorldStateManager();
  });

  describe('Initialization', () => {
    it('should initialize with empty world state', () => {
      const state = manager.getWorldState();
      expect(state.globalState).toEqual({});
      expect(state.consequenceQueue).toEqual([]);
    });

    it('should initialize with existing state', () => {
      const initial = {
        globalState: { mountain_monasteries: { mood: 'peaceful' } },
        consequenceQueue: [],
        lastUpdated: '2025-01-10T10:00:00Z'
      };
      manager = new WorldStateManager(initial);
      const state = manager.getWorldState();
      expect(state.globalState.mountain_monasteries.mood).toBe('peaceful');
    });
  });

  describe('Consequence Application', () => {
    it('should apply immediate consequences', () => {
      const consequence = {
        id: 'cons_1',
        type: 'immediate' as const,
        trigger: 'player_choice',
        effects: [{
          regionId: 'mountain_monasteries',
          changes: { temple_attitude: 'welcoming' }
        }]
      };
      
      manager.applyConsequence(consequence);
      const state = manager.getWorldState();
      expect(state.globalState.mountain_monasteries.temple_attitude).toBe('welcoming');
    });

    it('should queue delayed consequences', () => {
      const consequence = {
        id: 'cons_1',
        type: 'short_term' as const,
        trigger: 'player_choice',
        effects: [{
          regionId: 'mountain_monasteries',
          changes: { new_building: true }
        }],
        scheduledFor: '2025-01-15T10:00:00Z'
      };
      
      manager.applyConsequence(consequence);
      const state = manager.getWorldState();
      expect(state.consequenceQueue).toHaveLength(1);
      expect(state.consequenceQueue[0].id).toBe('cons_1');
    });

    it('should process consequence queue for ready consequences', () => {
      const pastDate = new Date();
      pastDate.setDate(pastDate.getDate() - 1);
      
      const consequence = {
        id: 'cons_1',
        type: 'short_term' as const,
        trigger: 'player_choice',
        effects: [{
          regionId: 'mountain_monasteries',
          changes: { new_building: true }
        }],
        scheduledFor: pastDate.toISOString()
      };
      
      manager.applyConsequence(consequence);
      manager.processConsequenceQueue();
      
      const state = manager.getWorldState();
      expect(state.consequenceQueue).toHaveLength(0);
      expect(state.globalState.mountain_monasteries.new_building).toBe(true);
    });
  });
});
```

#### Example: RegionManager Tests

```typescript
// frontend/src/core/regions/RegionManager.test.ts

import { describe, it, expect, beforeEach } from 'vitest';
import { RegionManager } from './RegionManager';

describe('RegionManager', () => {
  let manager: RegionManager;

  beforeEach(() => {
    manager = new RegionManager();
  });

  describe('Region State Management', () => {
    it('should update region state', () => {
      manager.updateRegionState('mountain_monasteries', {
        mood: 'peaceful',
        temple_attitude: 'welcoming'
      });
      
      const region = manager.getRegion('mountain_monasteries');
      expect(region?.state.mood).toBe('peaceful');
      expect(region?.state.temple_attitude).toBe('welcoming');
    });

    it('should add visual changes', () => {
      manager.updateRegionState('mountain_monasteries', {});
      manager.addVisualChange('mountain_monasteries', {
        description: 'New meditation path cleared',
        visualIndicator: 'new_path'
      });
      
      const region = manager.getRegion('mountain_monasteries');
      expect(region?.visualChanges).toHaveLength(1);
      expect(region?.visualChanges[0].description).toBe('New meditation path cleared');
    });

    it('should track location visits', () => {
      manager.visitLocation('mountain_monasteries', 'temple_garden');
      
      const region = manager.getRegion('mountain_monasteries');
      const location = region?.locations.temple_garden;
      expect(location?.visited).toBe(true);
      expect(location?.visitCount).toBe(1);
      expect(location?.lastVisited).toBeTruthy();
    });

    it('should increment visit count on multiple visits', () => {
      manager.visitLocation('mountain_monasteries', 'temple_garden');
      manager.visitLocation('mountain_monasteries', 'temple_garden');
      
      const region = manager.getRegion('mountain_monasteries');
      expect(region?.locations.temple_garden.visitCount).toBe(2);
    });
  });
});
```

#### Example: TimeManager Tests

```typescript
// frontend/src/core/time/TimeManager.test.ts

import { describe, it, expect, beforeEach } from 'vitest';
import { TimeManager } from './TimeManager';

describe('TimeManager', () => {
  let manager: TimeManager;

  beforeEach(() => {
    manager = new TimeManager();
  });

  describe('Activity Allocation', () => {
    it('should allocate activity and deduct points', () => {
      const success = manager.allocateActivity({
        type: 'dialogue',
        cost: 1,
        regionId: 'mountain_monasteries',
        mentorId: 'kenji'
      });
      
      expect(success).toBe(true);
      expect(manager.getRemainingPoints()).toBe(4);
      expect(manager.getAllocation().activities).toHaveLength(1);
    });

    it('should prevent allocation if insufficient points', () => {
      // Use all 5 points
      manager.allocateActivity({ type: 'dialogue', cost: 3, regionId: 'mountain_monasteries' });
      manager.allocateActivity({ type: 'travel', cost: 2, regionId: 'coastal_cities' });
      
      const success = manager.allocateActivity({
        type: 'dialogue',
        cost: 1,
        regionId: 'mountain_monasteries'
      });
      
      expect(success).toBe(false);
      expect(manager.getRemainingPoints()).toBe(0);
    });

    it('should check if activity can be performed', () => {
      expect(manager.canPerformActivity(5)).toBe(true);
      expect(manager.canPerformActivity(6)).toBe(false);
      
      manager.allocateActivity({ type: 'dialogue', cost: 3, regionId: 'mountain_monasteries' });
      expect(manager.canPerformActivity(3)).toBe(true);
      expect(manager.canPerformActivity(3)).toBe(false); // Only 2 remaining
    });
  });

  describe('Day Reset', () => {
    it('should reset attention points for new day', () => {
      manager.allocateActivity({ type: 'dialogue', cost: 3, regionId: 'mountain_monasteries' });
      expect(manager.getRemainingPoints()).toBe(2);
      
      manager.resetDay();
      
      expect(manager.getRemainingPoints()).toBe(5);
      expect(manager.getAllocation().activities).toHaveLength(0);
    });

    it('should advance date on reset', () => {
      const initialDate = manager.getAllocation().currentDate;
      manager.resetDay();
      const newDate = manager.getAllocation().currentDate;
      
      expect(newDate).not.toBe(initialDate);
    });
  });
});
```

### Backend Unit Tests

**Test Framework:** pytest  
**Location:** `backend/tests/unit/**/*.py`

#### Example: WorldStateService Tests

```python
# backend/tests/unit/test_world_state_service.py

import pytest
from app.services.world_state_service import WorldStateService
from app.models.world_state import Consequence

@pytest.fixture
def world_state_service(mock_world_state_repo):
    return WorldStateService(mock_world_state_repo)

class TestWorldStateService:
    async def test_get_world_state(self, world_state_service, mock_session_id):
        world_state = await world_state_service.get_world_state(mock_session_id)
        assert world_state is not None
        assert world_state.session_id == mock_session_id

    async def test_create_world_state(self, world_state_service, mock_session_id):
        world_state = await world_state_service.create_world_state(mock_session_id)
        assert world_state.global_state == {}
        assert world_state.consequence_queue == []

    async def test_update_world_state_applies_immediate(self, world_state_service):
        consequence = Consequence(
            type="immediate",
            trigger="player_choice",
            effects=[{
                "region_id": "mountain_monasteries",
                "changes": {"temple_attitude": "welcoming"}
            }]
        )
        
        world_state = await world_state_service.update_world_state(
            'test-session', [consequence]
        )
        assert world_state.global_state["mountain_monasteries"]["temple_attitude"] == "welcoming"

    async def test_update_world_state_queues_delayed(self, world_state_service):
        consequence = Consequence(
            type="short_term",
            trigger="player_choice",
            effects=[{
                "region_id": "mountain_monasteries",
                "changes": {"new_building": True}
            }],
            scheduled_for="2025-01-15T10:00:00Z"
        )
        
        world_state = await world_state_service.update_world_state(
            'test-session', [consequence]
        )
        assert len(world_state.consequence_queue) == 1
```

#### Example: TimeService Tests

```python
# backend/tests/unit/test_time_service.py

import pytest
from app.services.time_service import TimeService

@pytest.fixture
def time_service(mock_time_repo):
    return TimeService(mock_time_repo)

class TestTimeService:
    async def test_allocate_activity_deducts_points(self, time_service):
        allocation = await time_service.allocate_activity(
            session_id='test-session',
            activity_type='dialogue',
            cost=1,
            region_id='mountain_monasteries',
            mentor_id='kenji'
        )
        assert allocation.used_attention_points == 1
        assert len(allocation.activities) == 1

    async def test_allocate_activity_prevents_overallocation(self, time_service):
        # Use all 5 points
        await time_service.allocate_activity('test-session', 'dialogue', 3, 'mountain_monasteries')
        await time_service.allocate_activity('test-session', 'travel', 2, 'coastal_cities')
        
        with pytest.raises(ValueError, match="Insufficient attention points"):
            await time_service.allocate_activity('test-session', 'dialogue', 1, 'mountain_monasteries')
```

---

## Integration Testing

### Backend Integration Tests

**Test Framework:** pytest with FastAPI TestClient  
**Location:** `backend/tests/integration/**/*.py`

#### New Integration Test Suites for Phase 3

**Region Endpoints:**
- GET /api/regions
- GET /api/regions/{region_id}
- GET /api/regions/{session_id}/current
- POST /api/regions/{session_id}/travel
- Region state retrieval and updates

**World State Endpoints:**
- GET /api/world-state/{session_id}
- POST /api/world-state/{session_id}/update
- Consequence queue management
- State history retrieval

**Region State Endpoints:**
- GET /api/region-state/{session_id}/{region_id}
- GET /api/region-state/{session_id}/{region_id}/history
- Visual change tracking

**Time Management Endpoints:**
- GET /api/time/{session_id}/status
- POST /api/time/{session_id}/allocate
- POST /api/time/{session_id}/reset
- Activity logging and constraints

**Enhanced Dialogue Endpoints:**
- POST /api/dialogue/start (with region context)
- POST /api/dialogue/respond (with world state updates)
- Region-aware dialogue generation

#### Example: Region Navigation Flow Test

```python
# backend/tests/integration/test_region_navigation.py

async def test_region_travel_flow(client, authenticated_user, test_session):
    """Test complete region travel flow"""
    # Get initial region
    response = await client.get(f"/api/regions/{test_session.id}/current")
    assert response.status_code == 200
    
    # Travel to different region
    response = await client.post(
        f"/api/regions/{test_session.id}/travel",
        json={"region_id": "coastal_cities", "location_id": "market_square"}
    )
    assert response.status_code == 200
    assert response.json()["new_region_id"] == "coastal_cities"
    assert response.json()["attention_cost"] == 1
    
    # Verify region state created
    response = await client.get(
        f"/api/region-state/{test_session.id}/coastal_cities"
    )
    assert response.status_code == 200
```

#### Example: Consequence Application Test

```python
# backend/tests/integration/test_consequence_flow.py

async def test_consequence_applies_to_world_state(client, authenticated_user, test_session):
    """Test that consequences update world and region states"""
    # Update world state with consequence
    response = await client.post(
        f"/api/world-state/{test_session.id}/update",
        json={
            "trigger": "player_choice",
            "choice_id": "choice_123",
            "consequences": [{
                "type": "immediate",
                "effects": [{
                    "region_id": "mountain_monasteries",
                    "changes": {"temple_attitude": "welcoming"}
                }]
            }]
        }
    )
    assert response.status_code == 200
    
    # Verify region state updated
    response = await client.get(
        f"/api/region-state/{test_session.id}/mountain_monasteries"
    )
    assert response.json()["region_state"]["temple_attitude"] == "welcoming"
```

---

## E2E Testing with Playwright

### New E2E Test Scenarios for Phase 3

**Test Framework:** Playwright  
**Location:** `frontend/e2e/**/*.spec.ts`

#### Region Navigation Journey Test

```typescript
// frontend/e2e/region-navigation.spec.ts

import { test, expect } from '@playwright/test';

test('user can navigate between regions', async ({ page }) => {
  await loginAndStartSession(page);
  
  // Navigate to region selection
  await page.click('text=Regions');
  
  // Select different region
  await page.click('text=Coastal Trade Cities');
  await page.click('text=Travel');
  
  // Verify region changed
  await expect(page.locator('text=Coastal Trade Cities')).toBeVisible();
  await expect(page.locator('text=Attention Points')).toContainText('4/5');
});
```

#### World State Change Test

```typescript
// frontend/e2e/world-state-changes.spec.ts

test('choices create visible world changes', async ({ page }) => {
  await loginAndStartDialogue(page, 'kenji', 'mountain_monasteries');
  
  // Make choice that affects world
  await page.click('text=I will help clear the path');
  
  // Verify world change indicator appears
  await expect(page.locator('text=World Change')).toBeVisible();
  await expect(page.locator('text=New meditation path cleared')).toBeVisible();
  
  // Travel away and return
  await page.click('text=Regions');
  await page.click('text=Coastal Cities');
  await page.click('text=Travel');
  
  await page.click('text=Regions');
  await page.click('text=Mountain Monasteries');
  await page.click('text=Travel');
  
  // Verify change indicator still visible
  await expect(page.locator('text=✨')).toBeVisible();
});
```

#### Time Management Test

```typescript
// frontend/e2e/time-management.spec.ts

test('attention points constrain activities', async ({ page }) => {
  await loginAndStartSession(page);
  
  // Perform multiple activities
  await page.click('text=Mentors');
  await page.click('text=Marcus');
  await page.click('text=I control my actions');
  await expect(page.locator('text=4/5')).toBeVisible();
  
  await page.click('text=Regions');
  await page.click('text=Coastal Cities');
  await page.click('text=Travel');
  await expect(page.locator('text=3/5')).toBeVisible();
  
  // Use all points
  for (let i = 0; i < 3; i++) {
    await page.click('text=Explore');
    await page.click('text=Market Square');
  }
  
  // Verify can't perform more activities
  await expect(page.locator('text=0/5')).toBeVisible();
  await expect(page.locator('button:has-text("Dialogue")')).toBeDisabled();
});
```

---

## LLM Mocking Strategy

### Enhanced Mocking for Phase 3

**Strategy:** Mock LLM responses with region context

#### Region-Aware Response Mocks

```typescript
// frontend/src/mocks/llm-responses.ts

export const mockLLMResponses = {
  marcus: {
    mountain_monasteries: {
      level1: "I notice you've come to these mountains. What brings you here?",
      level2: "You're beginning to understand. What do you control in this search?"
    },
    coastal_cities: {
      level1: "I see you've traveled to the cities. What do you seek here?",
      level2: "The cities teach different lessons. What have you learned?"
    }
  },
  kenji: {
    mountain_monasteries: {
      level1: "The path is empty, yet full. What brings you to these peaks?",
      level2: "You see impermanence in the mountains. What do you cling to?"
    }
  }
};
```

#### World State-Aware Mocking

- Mock responses vary by region state
- References to world changes included in mocks
- Visual change context included in mock prompts

---

## Test Data Management

### New Test Fixtures for Phase 3

**Region Fixtures:**
- `fixtures/regions/mountain_monasteries.json`
- `fixtures/regions/coastal_cities.json`
- `fixtures/regions/open_grasslands.json`
- `fixtures/regions/region_states.json`

**World State Fixtures:**
- `fixtures/world_state/initial_state.json`
- `fixtures/world_state/with_changes.json`
- `fixtures/world_state/consequence_queue.json`

**Time Management Fixtures:**
- `fixtures/time/full_allocation.json`
- `fixtures/time/depleted_allocation.json`
- `fixtures/time/activity_log.json`

**Consequence Fixtures:**
- `fixtures/consequences/immediate.json`
- `fixtures/consequences/short_term.json`
- `fixtures/consequences/long_term.json`
- `fixtures/consequences/ripple_effect.json`

---

## Performance Testing

### Phase 3 Performance Targets

**API Response Times:**
- Region endpoints: < 200ms
- World state endpoints: < 300ms
- Time management endpoints: < 150ms
- Enhanced dialogue endpoints: < 400ms (with region/world state context)

**LLM Response Times:**
- Region-aware dialogue: < 8s
- World state-aware dialogue: < 9s

**Frontend Performance:**
- Region selection screen load: < 1s
- World state overview render: < 600ms
- Time management screen load: < 500ms
- Region map render: < 800ms

### New Performance Test Scenarios

- Multiple region state updates in sequence
- Consequence queue processing under load
- Time allocation with many activities
- Region navigation with state changes
- World state persistence across sessions

---

## Accessibility Testing

### Phase 3 Accessibility Considerations

**New Components:**
- Region cards: Keyboard navigation, ARIA labels
- World state indicators: Screen reader announcements
- Time management display: Accessible progress indicators
- Region map: Keyboard navigation, ARIA descriptions

**Testing:**
- WCAG 2.1 AA compliance maintained
- Screen reader testing for new components
- Keyboard navigation for region selection
- Color contrast for attention point indicators
- Focus management during region travel

---

## CI/CD Integration

### CI/CD Pipeline (Enhanced for Phase 3)

**Pipeline Steps:**
1. Lint and format check
2. Unit tests (frontend + backend)
3. Integration tests
4. E2E tests (Playwright)
5. Coverage report
6. Build artifacts

**Phase 3 Enhancements:**
- Additional test suites for regions, world state, and time management
- Extended timeout for E2E tests (10 minutes)
- Coverage thresholds maintained at 70%
- Performance regression tests

---

## Test Coverage Goals

### Coverage Targets

**Overall:** 70% (maintained from Phase 2)

**By Component:**
- WorldStateManager: 85%
- RegionManager: 85%
- TimeManager: 85%
- ConsequenceCalculator: 80%
- WorldStateService: 80%
- RegionService: 80%
- TimeService: 80%
- Enhanced DialogueService: 75%
- UI Components: 70%
- Backend Models: 75%

### Coverage Exclusions

- LLM service (mocked in tests)
- External API clients
- Configuration files
- Visual asset loading

---

## Phase 3 Test Scenarios

### Critical User Flows

#### 1. Region Navigation Journey
**Steps:**
1. User logs in
2. User starts in Mountain Monasteries
3. User travels to Coastal Cities (costs 1 point)
4. User explores Market Square (costs 1 point)
5. User travels back to Mountain Monasteries
6. User sees visual changes from previous visit

**Expected:**
- Travel costs attention points correctly
- Region state persists
- Visual changes visible on return
- Location visits tracked

#### 2. World State Changes
**Steps:**
1. User makes choice that affects world
2. Immediate consequence applied
3. World change indicator appears
4. Region state updated
5. User travels away and returns
6. Changes still visible

**Expected:**
- Immediate consequences apply instantly
- Visual change indicators appear
- State persists across sessions
- Changes visible on return

#### 3. Time Management Constraints
**Steps:**
1. User has 5 attention points
2. User performs dialogue (1 point)
3. User travels (1 point)
4. User explores (1 point)
5. User attempts another dialogue
6. User runs out of points
7. User cannot perform more activities

**Expected:**
- Points deducted correctly
- Activities logged
- Constraints enforced
- Clear feedback when depleted

#### 4. Consequence Queue Processing
**Steps:**
1. User makes choice with short-term consequence
2. Consequence queued
3. User views world state overview
4. Queued consequence visible
5. Time passes (day reset)
6. Consequence triggers
7. World state updates

**Expected:**
- Consequences queued correctly
- Scheduled time displayed
- Queue processing works
- State updates on trigger

#### 5. Multi-Region Journey
**Steps:**
1. User visits Mountain Monasteries
2. User makes changes there
3. User visits Coastal Cities
4. User makes changes there
5. User views world state overview
6. Both regions show changes

**Expected:**
- Multiple region states tracked
- Changes isolated per region
- World state overview shows all
- No cross-region contamination

#### 6. Returning to Changed Regions
**Steps:**
1. User visits region and makes changes
2. User travels to different region
3. User returns to first region
4. Visual change indicators shown
5. Dialogue reflects changes

**Expected:**
- Change indicators visible
- State changes reflected in dialogue
- History accessible
- Before/after comparison possible

### Edge Cases

- Region state at maximum changes
- Time allocation at 0 points
- Multiple rapid region travels
- Consequence queue with many items
- World state with all regions changed
- Time reset during active session
- Travel with insufficient points
- Consequence scheduled in past
- Region state with no changes
- Location visited multiple times

---

## Conclusion

This test strategy document provides comprehensive testing guidelines for Phase 3 implementation. The strategy maintains Phase 2 testing standards while adding extensive coverage for new systems: regions, world state, time management, and consequences.

**Key Testing Additions:**
1. Region navigation and state management tests
2. World state tracking and consequence tests
3. Time management and constraint tests
4. Visual change tracking tests
5. Multi-region journey tests
6. Enhanced E2E scenarios with spatial context

**Testing Principles Maintained:**
- 70% code coverage target
- Fast, reliable test execution
- Comprehensive E2E coverage
- LLM mocking for consistency
- Region and world state context in all tests

---

**Document Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Ready for Implementation

