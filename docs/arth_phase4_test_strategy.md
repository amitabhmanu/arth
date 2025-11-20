# ARTH Phase 4 - Test Strategy Document

**Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Testing Strategy for Phase 4 - Journal, Reflection & Synthesis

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
13. [Phase 4 Test Scenarios](#phase-4-test-scenarios)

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
- **Journal Testing:** Ensure journal entries are created, stored, and retrieved correctly (Phase 4)
- **Insight Testing:** Verify AI-generated insights are meaningful and accurate (Phase 4)
- **Synthesis Testing:** Ensure synthesis crises trigger and resolve correctly (Phase 4)
- **Reasoning Testing:** Verify free-text reasoning analysis works accurately (Phase 4)

### Testing Goals for Phase 4

- ✅ **75% code coverage** (unit + integration) - increased from Phase 3
- ✅ **All critical user flows** covered by E2E tests, including journal, insights, and synthesis flows
- ✅ **Zero flaky tests** in CI/CD
- ✅ **Fast test execution** (< 12 minutes for full suite - slightly increased due to LLM-dependent features)
- ✅ **LLM responses mocked** for reliable testing (journal generation, insights, reasoning analysis, synthesis)
- ✅ **Journal system** fully tested (auto-entry generation, player entries, search, filtering)
- ✅ **Insight generation** fully tested (pattern detection, contradiction identification, growth tracking)
- ✅ **Reasoning analysis** fully tested (framework detection, quality assessment, alignment)
- ✅ **Synthesis crisis** fully tested (trigger detection, conflict resolution, score calculation)
- ✅ **Reflection prompts** fully tested (generation, response, journal integration)
- ✅ **Pattern visualization** fully tested (chart generation, data accuracy, interactivity)

### Phase 4 Testing Focus Areas

**New Systems to Test:**
1. **Journal System**
   - Auto-entry generation (LLM-based)
   - Player-written entries
   - Entry search and filtering
   - Entry categorization and tagging
   - Reflection prompt integration
   - Entry persistence and retrieval

2. **Insight Generation System**
   - Pattern detection algorithms
   - Contradiction identification
   - Growth tracking over time
   - Philosophical alignment analysis
   - Confidence score calculation
   - Supporting data collection

3. **Reasoning Analysis System**
   - Free-text reasoning processing
   - Philosophical framework detection
   - Reasoning quality assessment
   - Alignment with choices
   - Suggestion generation

4. **Synthesis Crisis System**
   - Crisis trigger detection
   - Conflicting philosophy identification
   - Crisis situation generation
   - Resolution input and processing
   - Synthesis score calculation
   - Consequence application

5. **Pattern Analysis System**
   - Choice pattern detection
   - Philosophical alignment tracking
   - Temporal trend analysis
   - Visualization data generation
   - Chart rendering accuracy

6. **Reflection Prompt System**
   - Prompt generation
   - Response collection
   - Journal entry creation from responses
   - Prompt-answer matching

**Enhanced Systems:**
1. **Dialogue System** - Now includes reasoning analysis and reflection prompts
2. **Game State** - Now includes journal state, insights, and synthesis state
3. **UI Components** - New journal, insights, and synthesis components
4. **LLM Service** - Enhanced with journal, insight, reasoning, and synthesis generation

---

## Testing Pyramid

```mermaid
graph TD
    A[E2E Tests<br/>~25 tests<br/>Playwright] --> B[Integration Tests<br/>~90 tests<br/>pytest/FastAPI TestClient]
    B --> C[Unit Tests<br/>~500 tests<br/>Vitest/pytest]
    
    style A fill:#FFB6C1
    style B fill:#87CEEB
    style C fill:#90EE90
```

### Test Distribution

- **Unit Tests (75%):** Fast, isolated, test individual functions/classes
  - JournalManager: ~50 tests
  - InsightGenerator: ~45 tests
  - PatternAnalyzer: ~40 tests
  - SynthesisEngine: ~35 tests
  - ReasoningAnalyzer: ~30 tests
  - Enhanced GameState: ~30 tests
  - UI Components: ~80 tests (new journal/insights/synthesis components)
  - Backend Services: ~100 tests (new journal/insight/reasoning/synthesis services)
  - Backend Models: ~50 tests (new journal/insight/synthesis models)
  - Utilities: ~40 tests

- **Integration Tests (20%):** Test API endpoints, database interactions
  - Journal endpoints: ~15 tests
  - Insight endpoints: ~12 tests
  - Reasoning analysis endpoints: ~10 tests
  - Synthesis crisis endpoints: ~10 tests
  - Reflection prompt endpoints: ~8 tests
  - Pattern analysis endpoints: ~8 tests
  - Enhanced dialogue endpoints: ~15 tests (with reasoning analysis)
  - Journal entry generation flows: ~6 tests
  - Insight generation flows: ~6 tests

- **E2E Tests (5%):** Test complete user flows end-to-end
  - Journal entry creation and viewing: ~4 tests
  - Insight generation and viewing: ~4 tests
  - Reflection prompt flow: ~3 tests
  - Reasoning analysis flow: ~3 tests
  - Synthesis crisis trigger and resolution: ~4 tests
  - Pattern visualization: ~3 tests
  - Multi-feature integration: ~4 tests

### Test Count Comparison

| Test Type | Phase 3 | Phase 4 | Increase |
|-----------|---------|---------|----------|
| Unit Tests | ~400 | ~500 | +100 |
| Integration Tests | ~70 | ~90 | +20 |
| E2E Tests | ~20 | ~25 | +5 |
| **Total** | **~490** | **~615** | **+125** |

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
    "msw": "^2.0.0",
    "recharts": "^2.10.0"
  }
}
```

**No changes from Phase 3** - same testing stack, added recharts for pattern visualization testing

### Backend Testing Stack

```txt
pytest==7.4.0
pytest-asyncio==0.21.0
pytest-cov==4.1.0
httpx==0.25.0
faker==20.0.0
factory-boy==3.3.0
```

**No changes from Phase 3** - same testing stack

### Test Environment Setup

```bash
# Frontend test setup (unchanged)
npm install -D vitest @testing-library/react @playwright/test

# Backend test setup (unchanged)
pip install pytest pytest-asyncio pytest-cov httpx faker factory-boy

# Playwright browser installation
npx playwright install
```

### New Test Fixtures for Phase 4

**Journal Test Data:**
- Mock journal entry objects (auto, player, reflection, synthesis)
- Test entry scenarios (various categories, tags)
- Reflection prompt examples
- Entry search/filter test cases

**Insight Test Data:**
- Mock insight objects (pattern, contradiction, growth, alignment)
- Pattern detection examples
- Contradiction scenarios
- Growth tracking samples
- Confidence score variations

**Reasoning Analysis Test Data:**
- Free-text reasoning examples
- Framework detection test cases
- Quality assessment samples
- Alignment scenarios

**Synthesis Crisis Test Data:**
- Crisis trigger scenarios
- Conflicting philosophy examples
- Resolution input samples
- Synthesis score calculations

**Pattern Analysis Test Data:**
- Pattern data examples
- Visualization data samples
- Temporal trend scenarios
- Chart data variations

---

## Unit Testing

### Frontend Unit Tests

**Test Framework:** Vitest  
**Location:** `frontend/src/**/*.test.ts` or `frontend/src/**/*.test.tsx`

#### Example: JournalManager Tests

```typescript
// frontend/src/core/journal/JournalManager.test.ts

import { describe, it, expect, beforeEach } from 'vitest';
import { JournalManager } from './JournalManager';

describe('JournalManager', () => {
  let manager: JournalManager;

  beforeEach(() => {
    manager = new JournalManager();
  });

  describe('Entry Management', () => {
    it('should add journal entry', () => {
      const entry = {
        id: 'entry_1',
        entryType: 'player' as const,
        title: 'My Reflection',
        content: 'I learned something today...',
        category: 'reflection',
        tags: ['personal'],
        createdAt: new Date().toISOString()
      };
      
      manager.addEntry(entry);
      const state = manager.getJournalState();
      expect(state.entries).toHaveLength(1);
      expect(state.totalEntries).toBe(1);
    });

    it('should filter entries by type', () => {
      manager.addEntry({ ...mockEntry, entryType: 'auto' });
      manager.addEntry({ ...mockEntry, entryType: 'player' });
      
      const autoEntries = manager.getEntries({ entryType: 'auto' });
      expect(autoEntries).toHaveLength(1);
      expect(autoEntries[0].entryType).toBe('auto');
    });

    it('should search entries by query', () => {
      manager.addEntry({ ...mockEntry, title: 'Meeting with Kenji', content: 'Buddhist teachings' });
      manager.addEntry({ ...mockEntry, title: 'Stoic thoughts', content: 'Marcus spoke' });
      
      const results = manager.searchEntries('Kenji');
      expect(results).toHaveLength(1);
      expect(results[0].title).toContain('Kenji');
    });
  });
});
```

#### Example: InsightGenerator Tests

```typescript
// frontend/src/core/insights/InsightGenerator.test.ts

import { describe, it, expect } from 'vitest';
import { InsightGenerator } from './InsightGenerator';

describe('InsightGenerator', () => {
  const generator = new InsightGenerator();

  describe('Pattern Detection', () => {
    it('should generate pattern insight from consistent choices', () => {
      const choices = [
        { choice: 'prioritize_freedom', reasoning: 'I value individual freedom' },
        { choice: 'prioritize_freedom', reasoning: 'Freedom matters most' },
        { choice: 'prioritize_freedom', reasoning: 'I choose my own path' }
      ];
      
      const insight = generator.generatePatternInsight(choices, mockProfile);
      expect(insight).not.toBeNull();
      expect(insight?.insightType).toBe('pattern');
      expect(insight?.confidenceScore).toBeGreaterThan(0.7);
    });

    it('should return null if no clear pattern', () => {
      const choices = [
        { choice: 'option_a', reasoning: 'Reason 1' },
        { choice: 'option_b', reasoning: 'Reason 2' },
        { choice: 'option_c', reasoning: 'Reason 3' }
      ];
      
      const insight = generator.generatePatternInsight(choices, mockProfile);
      expect(insight).toBeNull();
    });
  });

  describe('Contradiction Detection', () => {
    it('should identify contradictions in choices', () => {
      const choices = [
        { choice: 'value_stability', reasoning: 'I value stability', timestamp: '2025-01-10' },
        { choice: 'choose_change', reasoning: 'Change is good', timestamp: '2025-01-12' }
      ];
      
      const insight = generator.generateContradictionInsight(choices);
      expect(insight).not.toBeNull();
      expect(insight?.insightType).toBe('contradiction');
    });
  });
});
```

#### Example: SynthesisEngine Tests

```typescript
// frontend/src/core/synthesis/SynthesisEngine.test.ts

import { describe, it, expect, beforeEach } from 'vitest';
import { SynthesisEngine } from './SynthesisEngine';

describe('SynthesisEngine', () => {
  let engine: SynthesisEngine;

  beforeEach(() => {
    engine = new SynthesisEngine();
  });

  describe('Crisis Detection', () => {
    it('should detect crisis when philosophies conflict', () => {
      const relationships = {
        lin: { philosophy: 'confucianism', level: 3 },
        marcus: { philosophy: 'stoicism', level: 3 }
      };
      
      const crisis = engine.checkCrisisTrigger(relationships, mockProfile, []);
      expect(crisis).not.toBeNull();
      expect(crisis?.conflictingPhilosophies.length).toBeGreaterThanOrEqual(2);
    });

    it('should return null if no conflicts', () => {
      const relationships = {
        kenji: { philosophy: 'buddhism', level: 2 }
      };
      
      const crisis = engine.checkCrisisTrigger(relationships, mockProfile, []);
      expect(crisis).toBeNull();
    });
  });

  describe('Crisis Resolution', () => {
    it('should calculate synthesis score', () => {
      const crisis = mockCrisis;
      const resolution = {
        choice: 'help_village',
        reasoning: 'I will help and explain to mentor',
        synthesisApproach: 'integrative'
      };
      
      const score = engine.resolveCrisis(crisis, resolution);
      expect(score).toBeGreaterThan(0);
    });
  });
});
```

### Backend Unit Tests

**Test Framework:** pytest  
**Location:** `backend/tests/unit/**/*.py`

#### Example: JournalService Tests

```python
# backend/tests/unit/test_journal_service.py

import pytest
from app.services.journal_service import JournalService

@pytest.fixture
def journal_service(mock_journal_repo, mock_llm_service):
    return JournalService(mock_journal_repo, mock_llm_service)

class TestJournalService:
    async def test_create_entry(self, journal_service):
        entry = await journal_service.create_entry(
            session_id='test-session',
            entry_type='player',
            title='My Reflection',
            content='I learned...',
            category='reflection',
            tags=['personal'],
            metadata={}
        )
        assert entry.title == 'My Reflection'
        assert entry.entry_type == 'player'

    async def test_generate_auto_entry(self, journal_service, mock_llm_service):
        mock_llm_service.generate_journal_entry.return_value = {
            'title': 'A conversation about impermanence',
            'content': 'Kenji spoke of...',
            'tags': ['buddhism', 'kenji']
        }
        
        entry = await journal_service.generate_auto_entry(
            session_id='test-session',
            trigger='dialogue_complete',
            context={'mentor_id': 'kenji', 'region_id': 'mountain_monasteries'}
        )
        assert entry.entry_type == 'auto'
        assert 'impermanence' in entry.title
```

#### Example: InsightService Tests

```python
# backend/tests/unit/test_insight_service.py

import pytest
from app.services.insight_service import InsightService

@pytest.fixture
def insight_service(mock_insight_repo, mock_choice_repo, mock_llm_service):
    return InsightService(mock_insight_repo, mock_choice_repo, mock_llm_service)

class TestInsightService:
    async def test_generate_insights(self, insight_service, mock_llm_service):
        mock_llm_service.analyze_for_insights.return_value = {
            'text': 'You consistently prioritize freedom',
            'supporting_data': {'choice_count': 8},
            'tags': ['existentialism'],
            'confidence': 0.87
        }
        
        insights = await insight_service.generate_insights(
            session_id='test-session',
            insight_types=['pattern']
        )
        assert len(insights) == 1
        assert insights[0].insight_type == 'pattern'
        assert insights[0].confidence_score == 0.87

    async def test_no_insight_if_low_confidence(self, insight_service, mock_llm_service):
        mock_llm_service.analyze_for_insights.return_value = {
            'text': 'Some pattern',
            'confidence': 0.5  # Below threshold
        }
        
        insights = await insight_service.generate_insights(
            session_id='test-session',
            insight_types=['pattern']
        )
        assert len(insights) == 0
```

---

## Integration Testing

### Backend Integration Tests

**Test Framework:** pytest with FastAPI TestClient  
**Location:** `backend/tests/integration/**/*.py`

#### New Integration Test Suites for Phase 4

**Journal Endpoints:**
- GET /api/journal/{session_id}/entries
- POST /api/journal/{session_id}/entries
- GET /api/journal/{session_id}/entries/{entry_id}
- PUT /api/journal/{session_id}/entries/{entry_id}
- DELETE /api/journal/{session_id}/entries/{entry_id}
- POST /api/journal/{session_id}/auto-entry
- Entry filtering and search

**Reflection Prompt Endpoints:**
- GET /api/journal/{session_id}/reflection-prompts
- POST /api/journal/{session_id}/reflection-prompts
- POST /api/journal/{session_id}/reflection-prompts/{prompt_id}/answer

**Insight Endpoints:**
- GET /api/insights/{session_id}
- POST /api/insights/{session_id}/generate
- POST /api/insights/{session_id}/{insight_id}/view

**Pattern Analysis Endpoints:**
- GET /api/patterns/{session_id}
- POST /api/patterns/{session_id}/analyze

**Reasoning Analysis Endpoints:**
- POST /api/reasoning/{session_id}/analyze

**Synthesis Crisis Endpoints:**
- GET /api/synthesis/{session_id}/crises
- POST /api/synthesis/{session_id}/crises/{crisis_id}/resolve
- POST /api/synthesis/{session_id}/check-trigger

#### Example: Journal Entry Flow Test

```python
# backend/tests/integration/test_journal_flow.py

async def test_journal_entry_creation_flow(client, authenticated_user, test_session):
    """Test complete journal entry creation and retrieval"""
    # Create player entry
    response = await client.post(
        f"/api/journal/{test_session.id}/entries",
        json={
            "entry_type": "player",
            "title": "My Reflection",
            "content": "I learned something important...",
            "category": "reflection",
            "tags": ["personal"]
        }
    )
    assert response.status_code == 200
    entry_id = response.json()["id"]
    
    # Retrieve entry
    response = await client.get(f"/api/journal/{test_session.id}/entries/{entry_id}")
    assert response.status_code == 200
    assert response.json()["title"] == "My Reflection"
    
    # Filter entries
    response = await client.get(
        f"/api/journal/{test_session.id}/entries?entry_type=player"
    )
    assert response.status_code == 200
    assert len(response.json()["entries"]) == 1
```

#### Example: Insight Generation Flow Test

```python
# backend/tests/integration/test_insight_generation.py

async def test_insight_generation_flow(client, authenticated_user, test_session, mock_llm):
    """Test insight generation from choices"""
    # Create choices that show pattern
    for i in range(5):
        await create_test_choice(test_session.id, "prioritize_freedom", "I value freedom")
    
    # Generate insights
    response = await client.post(
        f"/api/insights/{test_session.id}/generate",
        json={"insight_types": ["pattern"]}
    )
    assert response.status_code == 200
    assert response.json()["insights_generated"] > 0
    
    # Verify insights retrieved
    response = await client.get(f"/api/insights/{test_session.id}")
    assert response.status_code == 200
    assert len(response.json()["insights"]) > 0
```

#### Example: Synthesis Crisis Resolution Test

```python
# backend/tests/integration/test_synthesis_crisis.py

async def test_synthesis_crisis_resolution(client, authenticated_user, test_session):
    """Test synthesis crisis trigger and resolution"""
    # Check for crisis trigger
    response = await client.post(f"/api/synthesis/{test_session.id}/check-trigger")
    assert response.status_code == 200
    
    if response.json()["should_trigger"]:
        crisis_id = response.json()["crisis_id"]
        
        # Resolve crisis
        response = await client.post(
            f"/api/synthesis/{test_session.id}/crises/{crisis_id}/resolve",
            json={
                "choice": "help_village",
                "reasoning": "I will help and explain to mentor",
                "synthesis_approach": "integrative"
            }
        )
        assert response.status_code == 200
        assert response.json()["success"] is True
```

---

## E2E Testing with Playwright

### New E2E Test Scenarios for Phase 4

**Test Framework:** Playwright  
**Location:** `frontend/e2e/**/*.spec.ts`

#### Journal Entry Creation Test

```typescript
// frontend/e2e/journal-entry.spec.ts

import { test, expect } from '@playwright/test';

test('user can create and view journal entry', async ({ page }) => {
  await loginAndStartSession(page);
  
  // Navigate to journal
  await page.click('text=Journal');
  
  // Create new entry
  await page.click('text=New Entry');
  await page.fill('input[placeholder="Title"]', 'My Reflection');
  await page.fill('textarea[placeholder="Content"]', 'I learned something important today...');
  await page.selectOption('select[name="category"]', 'reflection');
  await page.click('text=Save Entry');
  
  // Verify entry appears
  await expect(page.locator('text=My Reflection')).toBeVisible();
});
```

#### Insight Generation Test

```typescript
// frontend/e2e/insight-generation.spec.ts

test('insights are generated and displayed', async ({ page }) => {
  await loginAndStartSession(page);
  
  // Make several choices
  await startDialogue(page, 'kenji');
  await makeChoice(page, 'I value individual freedom');
  await makeChoice(page, 'I choose my own path');
  await makeChoice(page, 'Freedom matters most');
  
  // Navigate to insights
  await page.click('text=Insights');
  
  // Generate insights
  await page.click('text=Generate Insights');
  await page.waitForSelector('text=Pattern Insight', { timeout: 15000 });
  
  // Verify insight appears
  await expect(page.locator('text=You consistently')).toBeVisible();
});
```

#### Reflection Prompt Test

```typescript
// frontend/e2e/reflection-prompt.spec.ts

test('reflection prompt appears and can be answered', async ({ page }) => {
  await loginAndStartSession(page);
  
  // Make significant choice
  await startDialogue(page, 'marcus');
  await makeChoice(page, 'I control my actions');
  
  // Verify reflection prompt appears
  await expect(page.locator('text=What does this choice reveal')).toBeVisible();
  
  // Answer prompt
  await page.fill('textarea[placeholder="Your response"]', 'I value personal agency');
  await page.click('text=Submit');
  
  // Verify response saved
  await expect(page.locator('text=Response saved')).toBeVisible();
});
```

#### Synthesis Crisis Test

```typescript
// frontend/e2e/synthesis-crisis.spec.ts

test('synthesis crisis triggers and can be resolved', async ({ page }) => {
  await loginAndStartSession(page);
  
  // Build relationships with conflicting philosophies
  await buildRelationship(page, 'lin', 3); // Confucianism
  await buildRelationship(page, 'marcus', 3); // Stoicism
  
  // Trigger crisis (should happen automatically)
  await page.waitForSelector('text=A Moment of Conflict', { timeout: 30000 });
  
  // Verify conflict displayed
  await expect(page.locator('text=Conflicting Perspectives')).toBeVisible();
  
  // Resolve crisis
  await page.fill('input[placeholder="What will you do"]', 'Help village and explain to mentor');
  await page.fill('textarea[placeholder="Explain your reasoning"]', 'Both duties matter, I will find a way to honor both');
  await page.check('input[value="integrative"]');
  await page.click('text=Resolve Crisis');
  
  // Verify resolution
  await expect(page.locator('text=Crisis Resolved')).toBeVisible();
});
```

#### Reasoning Analysis Test

```typescript
// frontend/e2e/reasoning-analysis.spec.ts

test('reasoning analysis works for free-text input', async ({ page }) => {
  await loginAndStartSession(page);
  
  await startDialogue(page, 'sage');
  
  // Enter free-text reasoning
  await page.click('text=Free Text');
  await page.fill('textarea[placeholder="Explain your reasoning"]', 
    'I believe individual freedom is more important than social harmony');
  await page.click('text=Submit');
  
  // Verify analysis appears
  await expect(page.locator('text=Philosophical Frameworks')).toBeVisible();
  await expect(page.locator('text=existentialism')).toBeVisible();
  await expect(page.locator('text=Confidence')).toBeVisible();
});
```

---

## LLM Mocking Strategy

### Enhanced Mocking for Phase 4

**Strategy:** Mock LLM responses for journal generation, insights, reasoning analysis, and synthesis

#### Journal Entry Generation Mocks

```typescript
// frontend/src/mocks/llm-responses.ts

export const mockJournalEntryGeneration = {
  dialogue_complete: {
    kenji: {
      title: "A conversation about impermanence",
      content: "Today I spoke with Kenji at the temple garden. His words about the transient nature of all things made me think deeply about my own attachments...",
      tags: ["buddhism", "kenji", "impermanence"]
    },
    marcus: {
      title: "On control and acceptance",
      content: "Marcus spoke of what we can and cannot control. His words resonated with my own struggles...",
      tags: ["stoicism", "marcus", "control"]
    }
  },
  choice_made: {
    significant: {
      title: "A choice that matters",
      content: "I made a choice today that revealed something about my values...",
      tags: ["choice", "reflection"]
    }
  }
};
```

#### Insight Generation Mocks

```typescript
export const mockInsightGeneration = {
  pattern: {
    existentialism: {
      text: "You consistently choose actions that prioritize individual freedom over social harmony.",
      supporting_data: { choice_count: 8, examples: ["choice_1", "choice_3"] },
      tags: ["existentialism", "individualism"],
      confidence: 0.87
    }
  },
  contradiction: {
    stability_vs_change: {
      text: "You said you value stability, but later chose change over tradition.",
      supporting_data: { examples: ["statement_1", "choice_2"] },
      tags: ["contradiction", "self-awareness"],
      confidence: 0.72
    }
  }
};
```

#### Reasoning Analysis Mocks

```typescript
export const mockReasoningAnalysis = {
  existentialism: {
    philosophical_frameworks: [
      { framework: "existentialism", confidence: 0.82, indicators: ["individual_freedom", "authentic_choice"] }
    ],
    reasoning_quality: { score: 0.78, strengths: ["clear_values"], weaknesses: [] },
    alignment_with_choice: 0.85,
    contradictions: [],
    suggestions: "Consider how your choice affects others."
  }
};
```

#### Synthesis Crisis Generation Mocks

```typescript
export const mockSynthesisCrisis = {
  conflicting_duties: {
    crisis_id: "conflicting_duties",
    crisis_type: "duty_conflict",
    crisis_state: {
      situation: "A village needs immediate help, but you've made a promise to meet a mentor at a specific time."
    },
    conflicting_philosophies: [
      {
        philosophy: "confucianism",
        mentor_id: "lin",
        position: "Duty to community comes first"
      },
      {
        philosophy: "stoicism",
        mentor_id: "marcus",
        position: "Keep your promises, maintain integrity"
      }
    ]
  }
};
```

### Backend LLM Mocking

```python
# backend/tests/fixtures/llm_mocks.py

@pytest.fixture
def mock_llm_service():
    service = MockLLMService()
    
    # Journal entry generation
    service.generate_journal_entry.return_value = {
        'title': 'A conversation about impermanence',
        'content': 'Kenji spoke of...',
        'tags': ['buddhism', 'kenji']
    }
    
    # Insight generation
    service.analyze_for_insights.return_value = {
        'text': 'You consistently prioritize freedom',
        'supporting_data': {'choice_count': 8},
        'tags': ['existentialism'],
        'confidence': 0.87
    }
    
    # Reasoning analysis
    service.analyze_reasoning.return_value = {
        'philosophical_frameworks': [
            {'framework': 'existentialism', 'confidence': 0.82}
        ],
        'reasoning_quality': {'score': 0.78},
        'alignment_with_choice': 0.85
    }
    
    return service
```

---

## Test Data Management

### New Test Fixtures for Phase 4

**Journal Fixtures:**
- `fixtures/journal/auto_entry.json`
- `fixtures/journal/player_entry.json`
- `fixtures/journal/reflection_entry.json`
- `fixtures/journal/synthesis_entry.json`
- `fixtures/journal/reflection_prompt.json`
- `fixtures/journal/entry_list.json`

**Insight Fixtures:**
- `fixtures/insights/pattern_insight.json`
- `fixtures/insights/contradiction_insight.json`
- `fixtures/insights/growth_insight.json`
- `fixtures/insights/alignment_insight.json`
- `fixtures/insights/insight_list.json`

**Pattern Analysis Fixtures:**
- `fixtures/patterns/philosophical_alignment.json`
- `fixtures/patterns/choice_patterns.json`
- `fixtures/patterns/temporal_trends.json`
- `fixtures/patterns/visualization_data.json`

**Reasoning Analysis Fixtures:**
- `fixtures/reasoning/existentialism_reasoning.json`
- `fixtures/reasoning/stoicism_reasoning.json`
- `fixtures/reasoning/mixed_frameworks.json`
- `fixtures/reasoning/quality_assessments.json`

**Synthesis Crisis Fixtures:**
- `fixtures/synthesis/conflicting_duties.json`
- `fixtures/synthesis/crisis_resolution.json`
- `fixtures/synthesis/synthesis_scores.json`

---

## Performance Testing

### Phase 4 Performance Targets

**API Response Times:**
- Journal endpoints: < 200ms
- Insight generation endpoints: < 500ms (LLM-dependent, mocked in tests)
- Reasoning analysis endpoints: < 400ms (LLM-dependent, mocked in tests)
- Synthesis crisis endpoints: < 300ms
- Pattern analysis endpoints: < 250ms
- Reflection prompt endpoints: < 150ms

**LLM Response Times (Production):**
- Journal entry generation: < 10s
- Insight generation: < 10s
- Reasoning analysis: < 8s
- Synthesis crisis generation: < 12s

**Frontend Performance:**
- Journal screen load: < 800ms
- Insights screen load: < 1s
- Synthesis crisis modal: < 500ms
- Pattern visualization render: < 1.2s
- Journal entry editor load: < 400ms

### New Performance Test Scenarios

- Journal entry creation with many existing entries
- Insight generation with large choice history
- Pattern analysis with extensive data
- Synthesis crisis with multiple active crises
- Reasoning analysis with long text input
- Reflection prompt with many unanswered prompts

---

## Accessibility Testing

### Phase 4 Accessibility Considerations

**New Components:**
- Journal entries: Keyboard navigation, ARIA labels, screen reader announcements
- Insight cards: Accessible confidence indicators, clear structure
- Pattern visualizations: Accessible charts, alternative text, keyboard navigation
- Reflection prompts: Focus management, clear form labels
- Synthesis crisis: Modal accessibility, keyboard trap, focus management
- Reasoning analysis: Accessible framework indicators, clear feedback

**Testing:**
- WCAG 2.1 AA compliance maintained
- Screen reader testing for journal, insights, and synthesis screens
- Keyboard navigation for all new components
- Color contrast for insight confidence scores
- Focus management during synthesis crisis resolution
- Accessible chart alternatives for pattern visualizations

---

## CI/CD Integration

### CI/CD Pipeline (Enhanced for Phase 4)

**Pipeline Steps:**
1. Lint and format check
2. Unit tests (frontend + backend)
3. Integration tests
4. E2E tests (Playwright)
5. Coverage report
6. Build artifacts

**Phase 4 Enhancements:**
- Additional test suites for journal, insights, reasoning, and synthesis
- Extended timeout for E2E tests (12 minutes due to LLM-dependent features)
- Coverage thresholds increased to 75%
- Performance regression tests for new endpoints
- LLM mocking verification in CI

---

## Test Coverage Goals

### Coverage Targets

**Overall:** 75% (increased from Phase 3)

**By Component:**
- JournalManager: 85%
- InsightGenerator: 85%
- PatternAnalyzer: 85%
- SynthesisEngine: 85%
- ReasoningAnalyzer: 80%
- JournalService: 80%
- InsightService: 80%
- SynthesisService: 80%
- ReasoningService: 80%
- PatternAnalysisService: 80%
- UI Components: 75%
- Backend Models: 75%

### Coverage Exclusions

- LLM service (mocked in tests)
- External API clients
- Configuration files
- Visual asset loading
- Chart rendering libraries (visual only)

---

## Phase 4 Test Scenarios

### Critical User Flows

#### 1. Journal Entry Creation and Viewing
**Steps:**
1. User makes significant choice
2. Auto-entry generated
3. User views journal
4. User creates player entry
5. User searches entries
6. User filters by category
7. User views entry detail

**Expected:**
- Auto-entries created after significant events
- Player entries saved correctly
- Search finds relevant entries
- Filters work correctly
- Entry detail shows full content

#### 2. Insight Generation and Discovery
**Steps:**
1. User makes multiple choices showing pattern
2. User navigates to Insights
3. User generates insights
4. Insights appear with confidence scores
5. User views insight detail
6. User sees pattern visualization

**Expected:**
- Insights generated from choice patterns
- Confidence scores accurate
- Supporting data displayed
- Pattern charts render correctly
- Insights persist across sessions

#### 3. Reflection Prompt Flow
**Steps:**
1. User makes significant choice
2. Reflection prompt appears
3. User reads prompt
4. User enters response
5. User submits response
6. Response saved to journal (optional)
7. Prompt marked as answered

**Expected:**
- Prompts appear after significant choices
- Responses saved correctly
- Journal integration works
- Prompts track answered status

#### 4. Reasoning Analysis Flow
**Steps:**
1. User enters free-text reasoning for choice
2. User submits choice
3. Reasoning analyzed by LLM
4. Framework detection displayed
5. Quality assessment shown
6. Alignment feedback provided
7. Suggestions displayed (if applicable)

**Expected:**
- Reasoning analyzed accurately
- Frameworks detected correctly
- Quality scores meaningful
- Alignment feedback accurate
- Suggestions helpful

#### 5. Synthesis Crisis Trigger and Resolution
**Steps:**
1. User builds relationships with conflicting philosophies
2. Crisis trigger conditions met
3. Crisis modal appears (cannot dismiss)
4. User reads situation and conflicts
5. User enters resolution
6. User explains reasoning
7. User selects synthesis approach
8. User submits resolution
9. Synthesis score calculated
10. Consequences applied
11. Return to game screen

**Expected:**
- Crisis triggers at correct conditions
- Modal cannot be dismissed
- Resolution input works
- Synthesis score calculated correctly
- Consequences applied appropriately

#### 6. Pattern Visualization Discovery
**Steps:**
1. User makes choices over time
2. User navigates to Insights
3. User views Patterns section
4. User sees philosophical alignment chart
5. User interacts with chart (hover, click)
6. User views detailed analysis

**Expected:**
- Charts render correctly
- Data accurate
- Interactive features work
- Temporal trends visible
- Detailed analysis accessible

### Edge Cases

- Journal with 1000+ entries
- Insight generation with no clear patterns
- Reasoning analysis with very long text
- Synthesis crisis with 3+ conflicting philosophies
- Pattern analysis with insufficient data
- Reflection prompt with no response
- Multiple insights generated simultaneously
- Journal entry with maximum character count
- Insight with 0% confidence (should not be shown)
- Synthesis crisis resolution with invalid approach
- Pattern visualization with empty data
- Reasoning analysis with no frameworks detected

---

## Conclusion

This test strategy document provides comprehensive testing guidelines for Phase 4 implementation. The strategy maintains Phase 3 testing standards while adding extensive coverage for new systems: journal, insights, reasoning analysis, synthesis, and reflection.

**Key Testing Additions:**
1. Journal system tests (auto-entry generation, player entries, search, filtering)
2. Insight generation tests (pattern detection, contradiction identification, growth tracking)
3. Reasoning analysis tests (framework detection, quality assessment, alignment)
4. Synthesis crisis tests (trigger detection, conflict resolution, score calculation)
5. Reflection prompt tests (generation, response, journal integration)
6. Pattern visualization tests (chart rendering, data accuracy, interactivity)
7. Enhanced E2E scenarios with journal, insights, and synthesis flows

**Testing Principles Maintained:**
- 75% code coverage target (increased from 70%)
- Fast, reliable test execution
- Comprehensive E2E coverage
- LLM mocking for consistency
- Journal, insight, and synthesis context in all tests

**Phase 4 Testing Challenges:**
- LLM-dependent features require extensive mocking
- Pattern visualization requires chart testing
- Synthesis crisis requires complex state management testing
- Reasoning analysis requires natural language processing validation
- Insight generation requires pattern detection algorithm testing

---

**Document Version:** 1.0  
**Last Updated:** January 2025  
**Status:** Ready for Implementation

