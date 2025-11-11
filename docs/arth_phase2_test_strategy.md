# ARTH Phase 2 - Test Strategy Document

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Testing Strategy for Phase 2 - Multiple Mentors & Relationships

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
13. [Phase 2 Test Scenarios](#phase-2-test-scenarios)

---

## Overview

### Testing Philosophy

- **Test Early, Test Often:** Tests written alongside code
- **Test Real User Flows:** E2E tests mirror actual user journeys
- **Fast Feedback:** Unit tests run in milliseconds
- **Reliable CI:** Tests must pass consistently in CI/CD
- **Maintainable:** Tests are as important as production code
- **Relationship Testing:** Comprehensive testing of relationship progression and impact
- **Multi-Mentor Testing:** Ensure mentor distinctiveness and cross-mentor interactions

### Testing Goals for Phase 2

- ✅ **70% code coverage** (unit + integration) - maintained from Phase 1
- ✅ **All critical user flows** covered by E2E tests, including multi-mentor flows
- ✅ **Zero flaky tests** in CI/CD
- ✅ **Fast test execution** (< 8 minutes for full suite - slightly increased due to more features)
- ✅ **LLM responses mocked** for reliable testing
- ✅ **Relationship system** fully tested (progression, impact, calculations)
- ✅ **Philosophical profile** tracking tested (alignment, patterns, updates)
- ✅ **Multi-mentor interactions** tested (switching, cross-references, distinctiveness)
- ✅ **Choice impact** system tested (relationship updates, profile changes)

### Phase 2 Testing Focus Areas

**New Systems to Test:**
1. **Relationship Tracking System**
   - Relationship level progression (1 → 4)
   - Understanding, Trust, Impact calculations
   - Progression history tracking
   - Level threshold detection

2. **Philosophical Profile System**
   - Alignment score calculations
   - Choice pattern detection
   - Dominant tradition identification
   - Profile updates from choices

3. **Multi-Mentor System**
   - Mentor selection and switching
   - Mentor distinctiveness (personality, speech patterns)
   - Cross-mentor dialogue references
   - Relationship context in dialogue

4. **Choice Impact System**
   - Relationship delta calculations
   - Profile alignment changes
   - Pattern detection from choices
   - Multi-mentor impact scenarios

**Enhanced Systems:**
1. **Dialogue System** - Now relationship-aware
2. **Game State** - Now includes relationships and profile
3. **UI Components** - New mentor and relationship components

---

## Testing Pyramid

```mermaid
graph TD
    A[E2E Tests<br/>~15 tests<br/>Playwright] --> B[Integration Tests<br/>~50 tests<br/>pytest/FastAPI TestClient]
    B --> C[Unit Tests<br/>~300 tests<br/>Vitest/pytest]
    
    style A fill:#FFB6C1
    style B fill:#87CEEB
    style C fill:#90EE90
```

### Test Distribution

- **Unit Tests (75%):** Fast, isolated, test individual functions/classes
  - RelationshipTracker: ~40 tests
  - PhilosophicalProfile: ~35 tests
  - ChoiceImpactAnalyzer: ~30 tests
  - Enhanced GameState: ~20 tests
  - UI Components: ~50 tests
  - Backend Services: ~60 tests
  - Backend Models: ~30 tests
  - Utilities: ~35 tests

- **Integration Tests (20%):** Test API endpoints, database interactions
  - Relationship endpoints: ~10 tests
  - Profile endpoints: ~8 tests
  - Enhanced dialogue endpoints: ~12 tests
  - Mentor endpoints: ~6 tests
  - Multi-mentor flows: ~8 tests
  - Database operations: ~6 tests

- **E2E Tests (5%):** Test complete user flows end-to-end
  - Multi-mentor journey: ~3 tests
  - Relationship progression: ~3 tests
  - Profile tracking: ~2 tests
  - Mentor switching: ~2 tests
  - Cross-mentor references: ~2 tests
  - Choice impact flows: ~3 tests

### Test Count Comparison

| Test Type | Phase 1 | Phase 2 | Increase |
|-----------|---------|---------|----------|
| Unit Tests | ~200 | ~300 | +100 |
| Integration Tests | ~30 | ~50 | +20 |
| E2E Tests | ~10 | ~15 | +5 |
| **Total** | **~240** | **~365** | **+125** |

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

**No changes from Phase 1** - same testing stack

### Backend Testing Stack

```txt
pytest==7.4.0
pytest-asyncio==0.21.0
pytest-cov==4.1.0
httpx==0.25.0
faker==20.0.0
factory-boy==3.3.0
```

**No changes from Phase 1** - same testing stack

### Test Environment Setup

```bash
# Frontend test setup (unchanged)
npm install -D vitest @testing-library/react @playwright/test

# Backend test setup (unchanged)
pip install pytest pytest-asyncio pytest-cov httpx faker factory-boy

# Playwright browser installation
npx playwright install
```

### New Test Fixtures for Phase 2

**Relationship Test Data:**
- Mock relationship objects for all levels (1-4)
- Test progression scenarios
- Edge cases (max values, level boundaries)

**Profile Test Data:**
- Mock alignment scores
- Choice pattern examples
- Dominant tradition scenarios

**Multi-Mentor Test Data:**
- Mock mentor data (Marcus, Kenji, Sage)
- Cross-mentor dialogue scenarios
- Relationship context variations

---

## Unit Testing

### Frontend Unit Tests

**Test Framework:** Vitest  
**Location:** `frontend/src/**/*.test.ts` or `frontend/src/**/*.test.tsx`

#### Example: RelationshipTracker Tests

```typescript
// frontend/src/core/relationships/RelationshipTracker.test.ts

import { describe, it, expect, beforeEach } from 'vitest';
import { RelationshipTracker } from './RelationshipTracker';

describe('RelationshipTracker', () => {
  let tracker: RelationshipTracker;

  beforeEach(() => {
    tracker = new RelationshipTracker();
  });

  describe('Initialization', () => {
    it('should initialize with empty relationships', () => {
      const relationships = tracker.getAllRelationships();
      expect(Object.keys(relationships)).toHaveLength(0);
    });

    it('should initialize with existing relationships', () => {
      const initial = {
        marcus: {
          mentorId: 'marcus',
          understanding: 45,
          trust: 38,
          impact: 42,
          level: 2,
          lastUpdated: '2025-01-10T10:00:00Z',
          progressionHistory: []
        }
      };
      tracker = new RelationshipTracker(initial);
      const relationships = tracker.getAllRelationships();
      expect(relationships.marcus).toBeDefined();
      expect(relationships.marcus.level).toBe(2);
    });
  });

  describe('Relationship Updates', () => {
    it('should update relationship values', () => {
      tracker.updateRelationship('marcus', 5, 3, 4);
      const relationship = tracker.getRelationship('marcus');
      expect(relationship?.understanding).toBe(5);
      expect(relationship?.trust).toBe(3);
      expect(relationship?.impact).toBe(4);
    });

    it('should clamp values to 0-100 range', () => {
      tracker.updateRelationship('marcus', 50, 50, 50);
      tracker.updateRelationship('marcus', 100, 100, 100); // Should clamp
      const relationship = tracker.getRelationship('marcus');
      expect(relationship?.understanding).toBe(100);
      expect(relationship?.trust).toBe(100);
      expect(relationship?.impact).toBe(100);
    });

    it('should calculate relationship level correctly', () => {
      // Level 1: avg < 26
      tracker.updateRelationship('marcus', 20, 20, 20);
      expect(tracker.getRelationship('marcus')?.level).toBe(1);

      // Level 2: avg 26-50
      tracker.updateRelationship('marcus', 30, 30, 30);
      expect(tracker.getRelationship('marcus')?.level).toBe(2);

      // Level 3: avg 51-75
      tracker.updateRelationship('marcus', 60, 60, 60);
      expect(tracker.getRelationship('marcus')?.level).toBe(3);

      // Level 4: avg >= 76
      tracker.updateRelationship('marcus', 80, 80, 80);
      expect(tracker.getRelationship('marcus')?.level).toBe(4);
    });

    it('should track progression history on level change', () => {
      tracker.updateRelationship('marcus', 20, 20, 20); // Level 1
      tracker.updateRelationship('marcus', 10, 10, 10); // Still Level 1
      tracker.updateRelationship('marcus', 10, 10, 10); // Level 2
      
      const relationship = tracker.getRelationship('marcus');
      expect(relationship?.progressionHistory).toHaveLength(2);
      expect(relationship?.progressionHistory[1].level).toBe(2);
    });
  });
});
```

#### Example: PhilosophicalProfile Tests

```typescript
// frontend/src/core/profile/PhilosophicalProfile.test.ts

import { describe, it, expect, beforeEach } from 'vitest';
import { PhilosophicalProfile } from './PhilosophicalProfile';

describe('PhilosophicalProfile', () => {
  let profile: PhilosophicalProfile;

  beforeEach(() => {
    profile = new PhilosophicalProfile();
  });

  describe('Alignment Updates', () => {
    it('should update alignment score', () => {
      profile.updateAlignment('stoicism', 10);
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores.stoicism).toBe(10);
    });

    it('should clamp alignment scores to 0-100', () => {
      profile.updateAlignment('stoicism', 50);
      profile.updateAlignment('stoicism', 100); // Should clamp
      const profileData = profile.getProfile();
      expect(profileData.alignmentScores.stoicism).toBe(100);
    });

    it('should update dominant traditions after alignment change', () => {
      profile.updateAlignment('stoicism', 45);
      profile.updateAlignment('buddhism', 30);
      profile.updateAlignment('existentialism', 25);
      
      const profileData = profile.getProfile();
      expect(profileData.dominantTraditions[0].tradition).toBe('stoicism');
      expect(profileData.dominantTraditions[0].score).toBe(45);
    });
  });

  describe('Choice Patterns', () => {
    it('should add new choice pattern', () => {
      profile.addChoicePattern('focus_on_control', ['stoicism']);
      const profileData = profile.getProfile();
      expect(profileData.choicePatterns).toHaveLength(1);
      expect(profileData.choicePatterns[0].pattern).toBe('focus_on_control');
      expect(profileData.choicePatterns[0].frequency).toBe(1);
    });

    it('should increment frequency for existing pattern', () => {
      profile.addChoicePattern('focus_on_control', ['stoicism']);
      profile.addChoicePattern('focus_on_control', ['stoicism']);
      const profileData = profile.getProfile();
      expect(profileData.choicePatterns[0].frequency).toBe(2);
    });
  });
});
```

#### Example: MentorCard Component Tests

```typescript
// frontend/src/ui/components/mentors/MentorCard.test.tsx

import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MentorCard } from './MentorCard';

describe('MentorCard', () => {
  const mockMentor = {
    id: 'marcus',
    name: 'Marcus',
    title: 'The Stoic Elder',
    description: 'Lost everything, found peace',
    philosophy: 'stoicism'
  };

  const mockRelationship = {
    mentorId: 'marcus',
    understanding: 45,
    trust: 38,
    impact: 42,
    level: 2,
    lastUpdated: '2025-01-10T10:00:00Z',
    progressionHistory: []
  };

  it('should render mentor information', () => {
    render(
      <MentorCard
        mentor={mockMentor}
        relationship={mockRelationship}
        onClick={vi.fn()}
      />
    );

    expect(screen.getByText('Marcus')).toBeInTheDocument();
    expect(screen.getByText('The Stoic Elder')).toBeInTheDocument();
  });

  it('should display relationship level', () => {
    render(
      <MentorCard
        mentor={mockMentor}
        relationship={mockRelationship}
        onClick={vi.fn()}
      />
    );

    expect(screen.getByText(/Level 2/)).toBeInTheDocument();
    expect(screen.getByText(/Student/)).toBeInTheDocument();
  });

  it('should show "Not Yet Met" for mentors without relationship', () => {
    render(
      <MentorCard
        mentor={mockMentor}
        onClick={vi.fn()}
      />
    );

    expect(screen.getByText(/Not Yet Met/)).toBeInTheDocument();
  });

  it('should call onClick when card is clicked', async () => {
    const user = userEvent.setup();
    const onClick = vi.fn();

    render(
      <MentorCard
        mentor={mockMentor}
        relationship={mockRelationship}
        onClick={onClick}
      />
    );

    await user.click(screen.getByText('Continue Conversation'));
    expect(onClick).toHaveBeenCalled();
  });
});
```

### Backend Unit Tests

**Test Framework:** pytest  
**Location:** `backend/tests/unit/**/*.py`

#### Example: RelationshipService Tests

```python
# backend/tests/unit/test_relationship_service.py

import pytest
from app.services.relationship_service import RelationshipService
from app.models.relationship import Relationship

@pytest.fixture
def relationship_service(mock_relationship_repo):
    return RelationshipService(mock_relationship_repo)

class TestRelationshipService:
    def test_get_relationship(self, relationship_service, mock_session_id, mock_mentor_id):
        relationship = await relationship_service.get_relationship(
            mock_session_id, mock_mentor_id
        )
        assert relationship is not None
        assert relationship.mentor_id == mock_mentor_id

    def test_update_relationship_increases_values(self, relationship_service):
        relationship = await relationship_service.update_relationship(
            session_id='test-session',
            mentor_id='marcus',
            understanding_delta=5,
            trust_delta=3,
            impact_delta=4,
            trigger='dialogue_exchange'
        )
        assert relationship.understanding_level == 5
        assert relationship.trust_level == 3
        assert relationship.impact_level == 4

    def test_update_relationship_clamps_to_100(self, relationship_service):
        # Set initial values to 95
        await relationship_service.update_relationship(
            session_id='test-session',
            mentor_id='marcus',
            understanding_delta=95,
            trust_delta=95,
            impact_delta=95,
            trigger='initial'
        )
        
        # Try to add 10 more
        relationship = await relationship_service.update_relationship(
            session_id='test-session',
            mentor_id='marcus',
            understanding_delta=10,
            trust_delta=10,
            impact_delta=10,
            trigger='dialogue'
        )
        assert relationship.understanding_level == 100
        assert relationship.trust_level == 100
        assert relationship.impact_level == 100

    def test_calculate_level_progression(self, relationship_service):
        # Level 1
        rel = await relationship_service.update_relationship(
            session_id='test-session',
            mentor_id='marcus',
            understanding_delta=20,
            trust_delta=20,
            impact_delta=20,
            trigger='initial'
        )
        assert rel.relationship_level == 1

        # Level 2
        rel = await relationship_service.update_relationship(
            session_id='test-session',
            mentor_id='marcus',
            understanding_delta=10,
            trust_delta=10,
            impact_delta=10,
            trigger='dialogue'
        )
        assert rel.relationship_level == 2

    def test_progression_history_on_level_change(self, relationship_service):
        # Start at level 1
        await relationship_service.update_relationship(
            session_id='test-session',
            mentor_id='marcus',
            understanding_delta=20,
            trust_delta=20,
            impact_delta=20,
            trigger='initial'
        )
        
        # Progress to level 2
        rel = await relationship_service.update_relationship(
            session_id='test-session',
            mentor_id='marcus',
            understanding_delta=10,
            trust_delta=10,
            impact_delta=10,
            trigger='dialogue'
        )
        
        assert len(rel.progression_history) == 2
        assert rel.progression_history[1]['level'] == 2
```

#### Example: ProfileService Tests

```python
# backend/tests/unit/test_profile_service.py

import pytest
from app.services.profile_service import ProfileService

@pytest.fixture
def profile_service(mock_profile_repo):
    return ProfileService(mock_profile_repo)

class TestProfileService:
    def test_analyze_choice_updates_alignment(self, profile_service):
        result = await profile_service.analyze_choice(
            session_id='test-session',
            choice_text='I control my actions and responses',
            choice_type='guided',
            context='dialogue_with_marcus',
            mentor_id='marcus'
        )
        
        assert 'stoicism' in result['alignment_changes']
        assert result['alignment_changes']['stoicism'] > 0

    def test_detect_pattern_from_choice(self, profile_service):
        result = await profile_service.analyze_choice(
            session_id='test-session',
            choice_text='I focus on what I can control',
            choice_type='guided',
            context='dialogue_with_marcus',
            mentor_id='marcus'
        )
        
        assert result['pattern_detected'] == 'focus_on_control'

    def test_update_dominant_traditions(self, profile_service):
        # Add multiple alignments
        await profile_service.analyze_choice(
            session_id='test-session',
            choice_text='I control my actions',
            choice_type='guided',
            context='dialogue_with_marcus',
            mentor_id='marcus'
        )
        
        await profile_service.analyze_choice(
            session_id='test-session',
            choice_text='I accept impermanence',
            choice_type='guided',
            context='dialogue_with_kenji',
            mentor_id='kenji'
        )
        
        profile = await profile_service.get_profile('test-session')
        assert len(profile.dominant_traditions) <= 3
        assert profile.dominant_traditions[0]['score'] >= profile.dominant_traditions[1]['score']
```

---

## Integration Testing

### Backend Integration Tests

**Test Framework:** pytest with FastAPI TestClient  
**Location:** `backend/tests/integration/**/*.py`

#### New Integration Test Suites for Phase 2

**Relationship Endpoints:**
- GET /api/relationships/{session_id}
- GET /api/relationships/{session_id}/{mentor_id}
- POST /api/relationships/{session_id}/update
- Relationship progression through multiple updates
- Level change detection and history tracking

**Profile Endpoints:**
- GET /api/profile/{session_id}
- POST /api/profile/{session_id}/analyze-choice
- Profile updates from multiple choices
- Dominant tradition calculation

**Enhanced Dialogue Endpoints:**
- POST /api/dialogue/start (with relationship context)
- POST /api/dialogue/respond (with relationship/profile updates)
- Cross-mentor dialogue references
- Relationship-aware dialogue generation

**Mentor Endpoints:**
- GET /api/mentors
- GET /api/mentors/{mentor_id}
- Mentor data retrieval and validation

#### Example: Relationship Flow Integration Test

```python
# backend/tests/integration/test_relationship_flow.py

async def test_relationship_progression_flow(client, authenticated_user, test_session):
    """Test complete relationship progression from Level 1 to Level 2"""
    # Start relationship
    response = await client.post(
        f"/api/relationships/{test_session.id}/update",
        json={
            "mentor_id": "marcus",
            "understanding_delta": 20,
            "trust_delta": 20,
            "impact_delta": 20,
            "trigger": "initial_meeting"
        }
    )
    assert response.status_code == 200
    assert response.json()["relationship_level"] == 1

    # Progress through dialogue
    for _ in range(5):
        response = await client.post(
            f"/api/relationships/{test_session.id}/update",
            json={
                "mentor_id": "marcus",
                "understanding_delta": 2,
                "trust_delta": 2,
                "impact_delta": 2,
                "trigger": "dialogue_exchange"
            }
        )
    
    # Should reach Level 2
    final_response = await client.get(
        f"/api/relationships/{test_session.id}/marcus"
    )
    assert final_response.json()["relationship_level"] == 2
    assert len(final_response.json()["progression_history"]) == 2
```

#### Example: Choice Impact Integration Test

```python
# backend/tests/integration/test_choice_impact.py

async def test_choice_impacts_relationship_and_profile(client, authenticated_user, test_session):
    """Test that choices update both relationship and profile"""
    # Analyze a choice
    response = await client.post(
        f"/api/profile/{test_session.id}/analyze-choice",
        json={
            "choice_text": "I control my actions and responses",
            "choice_type": "guided",
            "context": "dialogue_with_marcus",
            "mentor_id": "marcus"
        }
    )
    
    assert response.status_code == 200
    impact = response.json()["impact"]
    
    # Check relationship changes
    assert "marcus" in impact["relationship_changes"]
    assert impact["relationship_changes"]["marcus"]["understanding_delta"] > 0
    
    # Check profile changes
    assert "stoicism" in impact["alignment_changes"]
    assert impact["alignment_changes"]["stoicism"] > 0
```

---

## E2E Testing with Playwright

### New E2E Test Scenarios for Phase 2

**Test Framework:** Playwright  
**Location:** `frontend/e2e/**/*.spec.ts`

#### Multi-Mentor Journey Test

```typescript
// frontend/e2e/multi-mentor-journey.spec.ts

import { test, expect } from '@playwright/test';

test('user can interact with multiple mentors and build relationships', async ({ page }) => {
  // Login and create session
  await page.goto('/login');
  await page.fill('[name="username"]', 'testuser');
  await page.fill('[name="password"]', 'password');
  await page.click('button[type="submit"]');
  
  // Navigate to mentor selection
  await page.click('text=Mentor Selection');
  
  // Meet Marcus
  await page.click('text=Marcus');
  await page.click('text=Meet for the First Time');
  
  // Have dialogue with Marcus
  await page.click('text=I control my actions');
  await expect(page.locator('text=Understanding')).toBeVisible();
  
  // Switch to Kenji
  await page.click('text=Mentors');
  await page.click('text=Kenji');
  await page.click('text=Meet for the First Time');
  
  // Verify relationship with Marcus is preserved
  await page.click('text=Relationships');
  await expect(page.locator('text=Marcus')).toBeVisible();
  await expect(page.locator('text=Level 1')).toBeVisible();
});
```

#### Relationship Progression Test

```typescript
// frontend/e2e/relationship-progression.spec.ts

test('relationship progresses through levels', async ({ page }) => {
  // Setup: Login and start dialogue
  await loginAndStartDialogue(page, 'marcus');
  
  // Have multiple dialogue exchanges
  for (let i = 0; i < 5; i++) {
    await page.click('text=I control my actions');
    await page.waitForSelector('text=Relationship Update');
  }
  
  // Check relationship level
  await page.click('text=Relationships');
  await expect(page.locator('text=Level 2')).toBeVisible();
  await expect(page.locator('text=Student')).toBeVisible();
});
```

#### Profile Tracking Test

```typescript
// frontend/e2e/profile-tracking.spec.ts

test('philosophical profile updates from choices', async ({ page }) => {
  await loginAndStartDialogue(page, 'marcus');
  
  // Make Stoic-aligned choices
  await page.click('text=I control my actions');
  await page.click('text=I accept what cannot be changed');
  
  // Check profile
  await page.click('text=Profile');
  await expect(page.locator('text=Stoicism')).toBeVisible();
  await expect(page.locator('text=Focus on Control')).toBeVisible();
});
```

---

## LLM Mocking Strategy

### Enhanced Mocking for Phase 2

**Strategy:** Mock LLM responses for all mentors with relationship context

#### Multi-Mentor Response Mocks

```typescript
// frontend/src/mocks/llm-responses.ts

export const mockLLMResponses = {
  marcus: {
    level1: "I notice you've been seeking something. Tell me, what brings you here?",
    level2: "You're beginning to understand. What do you control in this search?",
    level3: "We've walked this path together. Tell me, how has your understanding changed?",
    level4: "You've become a true student of virtue. Let us discuss what truly matters."
  },
  kenji: {
    level1: "The path is empty, yet full. What brings you here?",
    level2: "You see impermanence. What do you cling to?",
    level3: "We've shared many moments. What have you learned about attachment?",
    level4: "You understand the way. Let us speak of emptiness."
  },
  sage: {
    level1: "So you're searching for meaning? Tell me, what have you found so far?",
    level2: "You're creating your own path. What meaning have you made?",
    level3: "We've explored together. What have you discovered about yourself?",
    level4: "You've found your authentic voice. Let's discuss what you've created."
  }
};
```

#### Relationship-Aware Mocking

- Mock responses vary by relationship level
- Cross-mentor references mocked for Level 3+
- Relationship context included in mock prompts

---

## Test Data Management

### New Test Fixtures for Phase 2

**Relationship Fixtures:**
- `fixtures/relationships/level_1.json` - Acquaintance level
- `fixtures/relationships/level_2.json` - Student level
- `fixtures/relationships/level_3.json` - Friend level
- `fixtures/relationships/level_4.json` - Confidant level

**Profile Fixtures:**
- `fixtures/profiles/stoic_aligned.json`
- `fixtures/profiles/buddhist_aligned.json`
- `fixtures/profiles/mixed_alignment.json`

**Multi-Mentor Fixtures:**
- `fixtures/mentors/marcus.json`
- `fixtures/mentors/kenji.json`
- `fixtures/mentors/sage.json`

---

## Performance Testing

### Phase 2 Performance Targets

**API Response Times:**
- Relationship endpoints: < 200ms
- Profile endpoints: < 200ms
- Enhanced dialogue endpoints: < 300ms (with relationship context)
- Mentor endpoints: < 100ms

**LLM Response Times:**
- Relationship-aware dialogue: < 8s (slightly increased due to context)
- Cross-mentor references: < 10s (when applicable)

**Frontend Performance:**
- Mentor selection screen load: < 1s
- Relationship overview render: < 500ms
- Profile chart render: < 500ms

### New Performance Test Scenarios

- Multiple relationship updates in sequence
- Profile updates from multiple choices
- Mentor switching performance
- Relationship calculation under load

---

## Accessibility Testing

### Phase 2 Accessibility Considerations

**New Components:**
- Mentor cards: Keyboard navigation, ARIA labels
- Relationship progress bars: Screen reader announcements
- Profile charts: Accessible data tables
- Relationship update indicators: ARIA live regions

**Testing:**
- WCAG 2.1 AA compliance maintained
- Screen reader testing for new components
- Keyboard navigation for mentor selection
- Color contrast for relationship level indicators

---

## CI/CD Integration

### CI/CD Pipeline (Unchanged from Phase 1)

**Pipeline Steps:**
1. Lint and format check
2. Unit tests (frontend + backend)
3. Integration tests
4. E2E tests (Playwright)
5. Coverage report
6. Build artifacts

**Phase 2 Enhancements:**
- Additional test suites for relationships and profiles
- Extended timeout for E2E tests (8 minutes)
- Coverage thresholds maintained at 70%

---

## Test Coverage Goals

### Coverage Targets

**Overall:** 70% (maintained from Phase 1)

**By Component:**
- RelationshipTracker: 85%
- PhilosophicalProfile: 85%
- RelationshipService: 80%
- ProfileService: 80%
- Enhanced DialogueService: 75%
- UI Components: 70%
- Backend Models: 75%

### Coverage Exclusions

- LLM service (mocked in tests)
- External API clients
- Configuration files

---

## Phase 2 Test Scenarios

### Critical User Flows

#### 1. Multi-Mentor Journey
**Steps:**
1. User logs in
2. User selects Marcus
3. User has dialogue with Marcus (3 exchanges)
4. User switches to Kenji
5. User has dialogue with Kenji (3 exchanges)
6. User views relationship overview
7. User views philosophical profile

**Expected:**
- Relationships tracked for both mentors
- Profile shows mixed alignment
- Dialogue context preserved for each mentor

#### 2. Relationship Progression
**Steps:**
1. User meets Marcus (Level 1)
2. User has 5 meaningful dialogues
3. Relationship progresses to Level 2
4. User views progression history
5. User continues dialogue (Level 2 content)

**Expected:**
- Level change detected correctly
- Progression history updated
- Dialogue depth increases at Level 2

#### 3. Choice Impact
**Steps:**
1. User makes Stoic-aligned choice
2. Relationship with Marcus increases
3. Profile alignment updates
4. Pattern detected
5. User makes Buddhist-aligned choice
6. Profile shows mixed alignment

**Expected:**
- Relationship deltas applied correctly
- Profile alignment updated
- Patterns tracked accurately
- Dominant traditions recalculated

#### 4. Cross-Mentor References
**Steps:**
1. User reaches Level 3 with Marcus
2. User reaches Level 2 with Kenji
3. User talks to Marcus
4. Marcus references Kenji in dialogue

**Expected:**
- Cross-mentor reference appears naturally
- Reference is contextually appropriate
- User can navigate to Kenji's relationship

#### 5. Mentor Switching
**Steps:**
1. User is in dialogue with Marcus
2. User clicks "Mentors" navigation
3. User selects Kenji
4. User continues dialogue with Kenji
5. User switches back to Marcus
6. Marcus dialogue history preserved

**Expected:**
- Smooth mentor switching
- Dialogue context maintained
- Relationship context displayed correctly

### Edge Cases

- Relationship at maximum values (100/100/100)
- Profile with all traditions at 0
- Switching mentors without any dialogue
- Multiple rapid relationship updates
- Profile updates from conflicting choices

---

## Conclusion

This test strategy document provides comprehensive testing guidelines for Phase 2 implementation. The strategy maintains Phase 1 testing standards while adding extensive coverage for new systems: relationships, philosophical profiles, multi-mentor interactions, and choice impact.

**Key Testing Additions:**
1. Relationship tracking and progression tests
2. Philosophical profile calculation tests
3. Multi-mentor interaction tests
4. Choice impact system tests
5. Cross-mentor reference tests
6. Enhanced E2E scenarios

**Testing Principles Maintained:**
- 70% code coverage target
- Fast, reliable test execution
- Comprehensive E2E coverage
- LLM mocking for consistency

---

**Document Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Ready for Implementation

