# ARTH Phase 1 - Test Strategy Document

**Version:** 1.0  
**Last Updated:** November 2025  
**Status:** Testing Strategy for Phase 1 MVP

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
13. [Phase 1 Test Scenarios](#phase-1-test-scenarios)

---

## Overview

### Testing Philosophy

- **Test Early, Test Often:** Tests written alongside code
- **Test Real User Flows:** E2E tests mirror actual user journeys
- **Fast Feedback:** Unit tests run in milliseconds
- **Reliable CI:** Tests must pass consistently in CI/CD
- **Maintainable:** Tests are as important as production code

### Testing Goals for Phase 1

- ✅ **70% code coverage** (unit + integration)
- ✅ **All critical user flows** covered by E2E tests
- ✅ **Zero flaky tests** in CI/CD
- ✅ **Fast test execution** (< 5 minutes for full suite)
- ✅ **LLM responses mocked** for reliable testing

---

## Testing Pyramid

```mermaid
graph TD
    A[E2E Tests<br/>~10 tests<br/>Playwright] --> B[Integration Tests<br/>~30 tests<br/>pytest/FastAPI TestClient]
    B --> C[Unit Tests<br/>~200 tests<br/>Vitest/pytest]
    
    style A fill:#FFB6C1
    style B fill:#87CEEB
    style C fill:#90EE90
```

### Test Distribution

- **Unit Tests (70%):** Fast, isolated, test individual functions/classes
- **Integration Tests (20%):** Test API endpoints, database interactions
- **E2E Tests (10%):** Test complete user flows end-to-end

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

### Backend Testing Stack

```txt
pytest==7.4.0
pytest-asyncio==0.21.0
pytest-cov==4.1.0
httpx==0.25.0
faker==20.0.0
factory-boy==3.3.0
```

### Test Environment Setup

```bash
# Frontend test setup
npm install -D vitest @testing-library/react @playwright/test

# Backend test setup
pip install pytest pytest-asyncio pytest-cov httpx faker factory-boy

# Playwright browser installation
npx playwright install
```

---

## Unit Testing

### Frontend Unit Tests

**Test Framework:** Vitest  
**Location:** `frontend/src/**/*.test.ts` or `frontend/src/**/*.test.tsx`

#### Example: GameState Tests

```typescript
// frontend/src/core/gameState/GameState.test.ts

import { describe, it, expect, beforeEach } from 'vitest';
import { GameState } from './GameState';

describe('GameState', () => {
  let gameState: GameState;

  beforeEach(() => {
    gameState = new GameState();
  });

  describe('Initialization', () => {
    it('should initialize with default state', () => {
      const state = gameState.getState();
      expect(state.currentMentor).toBeNull();
      expect(state.dialogueState.currentSequence).toBe(0);
      expect(state.choices).toEqual([]);
    });
  });

  describe('Mentor Management', () => {
    it('should set current mentor', () => {
      gameState.setCurrentMentor('marcus');
      expect(gameState.getCurrentMentor()).toBe('marcus');
    });

    it('should clear current mentor', () => {
      gameState.setCurrentMentor('marcus');
      gameState.setCurrentMentor(null);
      expect(gameState.getCurrentMentor()).toBeNull();
    });
  });

  describe('Dialogue State', () => {
    it('should update dialogue state', () => {
      gameState.updateDialogueState(
        1,
        'Hello, traveler.',
        'Hello, Marcus.'
      );
      
      const state = gameState.getState();
      expect(state.dialogueState.currentSequence).toBe(1);
      expect(state.dialogueState.lastMentorMessage).toBe('Hello, traveler.');
      expect(state.dialogueState.lastPlayerInput).toBe('Hello, Marcus.');
    });
  });

  describe('Choices', () => {
    it('should add choice to history', () => {
      gameState.addChoice({
        type: 'guided',
        text: 'I control my actions',
        context: 'dialogue_with_marcus'
      });

      const choices = gameState.getChoices();
      expect(choices).toHaveLength(1);
      expect(choices[0].choiceText).toBe('I control my actions');
      expect(choices[0].type).toBe('guided');
    });
  });

  describe('Serialization', () => {
    it('should serialize to JSON', () => {
      gameState.setCurrentMentor('marcus');
      const json = gameState.toJSON();
      const parsed = JSON.parse(json);
      expect(parsed.currentMentor).toBe('marcus');
    });

    it('should deserialize from JSON', () => {
      const json = JSON.stringify({
        currentMentor: 'marcus',
        dialogueState: { currentSequence: 1, lastMentorMessage: 'Hello', lastPlayerInput: null },
        choices: []
      });
      const restored = GameState.fromJSON(json);
      expect(restored.getCurrentMentor()).toBe('marcus');
    });
  });
});
```

#### Example: DialogueEngine Tests

```typescript
// frontend/src/core/dialogue/DialogueEngine.test.ts

import { describe, it, expect } from 'vitest';
import { DialogueEngine } from './DialogueEngine';

describe('DialogueEngine', () => {
  const engine = new DialogueEngine();

  describe('Input Validation', () => {
    it('should validate guided input', () => {
      expect(engine.validateInput('Option 1', 'guided')).toBe(true);
      expect(engine.validateInput('', 'guided')).toBe(false);
    });

    it('should validate free text input', () => {
      expect(engine.validateInput('This is a valid response', 'free_text')).toBe(true);
      expect(engine.validateInput('Hi', 'free_text')).toBe(false); // Too short
      expect(engine.validateInput('a'.repeat(501), 'free_text')).toBe(false); // Too long
    });
  });

  describe('Context Building', () => {
    it('should build dialogue context', () => {
      const history = [
        { mentorMessage: 'Hello', playerInput: 'Hi', sequence: 1 }
      ];
      const context = engine.buildContext('session-1', 'marcus', history, 2);
      
      expect(context.sessionId).toBe('session-1');
      expect(context.mentorId).toBe('marcus');
      expect(context.conversationHistory).toHaveLength(1);
      expect(context.currentSequence).toBe(2);
    });
  });
});
```

#### Example: React Component Tests

```typescript
// frontend/src/ui/components/dialogue/DialogueView.test.tsx

import { describe, it, expect, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { DialogueView } from './DialogueView';

describe('DialogueView', () => {
  const mockProps = {
    sessionId: 'test-session',
    mentorId: 'marcus',
    onSave: vi.fn(),
    onMenu: vi.fn(),
    onSettings: vi.fn()
  };

  it('should render mentor avatar', () => {
    render(<DialogueView {...mockProps} />);
    expect(screen.getByText('Marcus')).toBeInTheDocument();
    expect(screen.getByText('The Stoic Elder')).toBeInTheDocument();
  });

  it('should show start conversation button initially', () => {
    render(<DialogueView {...mockProps} />);
    expect(screen.getByText('Start Conversation')).toBeInTheDocument();
  });

  it('should display dialogue history', async () => {
    const history = [
      { mentorMessage: 'Hello', playerInput: 'Hi', sequence: 1 }
    ];
    render(<DialogueView {...mockProps} dialogueHistory={history} />);
    
    expect(screen.getByText('Hello')).toBeInTheDocument();
    expect(screen.getByText('Hi')).toBeInTheDocument();
  });

  it('should call onSendMessage when choice is selected', async () => {
    const user = userEvent.setup();
    const onSendMessage = vi.fn();
    
    const currentMessage = {
      mentor_message: 'What do you control?',
      options: [
        { id: 'opt1', type: 'guided', text: 'I control my actions' }
      ]
    };

    render(
      <DialogueView 
        {...mockProps} 
        currentMessage={currentMessage}
        onSendMessage={onSendMessage}
      />
    );

    await user.click(screen.getByText('I control my actions'));
    
    expect(onSendMessage).toHaveBeenCalledWith(
      'I control my actions',
      'opt1'
    );
  });
});
```

### Backend Unit Tests

**Test Framework:** pytest  
**Location:** `backend/tests/unit/`

#### Example: DialogueService Tests

```python
# backend/tests/unit/test_dialogue_service.py

import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from app.services.dialogue_service import DialogueService
from app.models.dialogue import DialogueContext, DialogueResponse

@pytest.fixture
def mock_llm_service():
    service = AsyncMock()
    service.generate_dialogue = AsyncMock()
    return service

@pytest.fixture
def mock_dialogue_repo():
    repo = AsyncMock()
    repo.get_history = AsyncMock(return_value=[])
    repo.save_message = AsyncMock()
    return repo

@pytest.fixture
def mock_session_repo():
    repo = AsyncMock()
    session = MagicMock()
    session.game_state = {
        "currentMentor": None,
        "dialogueState": {"currentSequence": 0, "lastMentorMessage": None, "lastPlayerInput": None},
        "choices": []
    }
    repo.get = AsyncMock(return_value=session)
    repo.update = AsyncMock()
    return repo

@pytest.fixture
def dialogue_service(mock_llm_service, mock_dialogue_repo, mock_session_repo):
    return DialogueService(
        mock_llm_service,
        mock_dialogue_repo,
        mock_session_repo
    )

@pytest.mark.asyncio
async def test_start_dialogue(dialogue_service, mock_llm_service, mock_session_repo):
    # Arrange
    mock_response = DialogueResponse(
        mentor_message="Hello, traveler.",
        options=[],
        sequence_number=1,
        metadata={}
    )
    mock_llm_service.generate_dialogue.return_value = mock_response
    
    # Act
    response = await dialogue_service.start_dialogue(
        session_id="test-session",
        mentor_id="marcus",
        context="first_meeting"
    )
    
    # Assert
    assert response.mentor_message == "Hello, traveler."
    assert response.sequence_number == 1
    mock_llm_service.generate_dialogue.assert_called_once()
    mock_session_repo.update.assert_called_once()

@pytest.mark.asyncio
async def test_respond_updates_game_state(dialogue_service, mock_llm_service, mock_session_repo):
    # Arrange
    mock_response = DialogueResponse(
        mentor_message="That's a thoughtful answer.",
        options=[],
        sequence_number=2,
        metadata={}
    )
    mock_llm_service.generate_dialogue.return_value = mock_response
    
    # Act
    response = await dialogue_service.respond(
        session_id="test-session",
        mentor_id="marcus",
        player_input="I control my actions",
        input_type="guided",
        choice_id="opt1",
        sequence_number=1
    )
    
    # Assert
    assert response.sequence_number == 2
    mock_session_repo.update.assert_called_once()
    update_call = mock_session_repo.update.call_args
    game_state = update_call[1]["game_state"]
    assert game_state["dialogueState"]["currentSequence"] == 2
    assert len(game_state["choices"]) == 1
```

#### Example: LLMService Tests

```python
# backend/tests/unit/test_llm_service.py

import pytest
from unittest.mock import AsyncMock, patch
from app.services.llm_service import LLMService

@pytest.fixture
def llm_service():
    with patch('app.services.llm_service.OpenAI') as mock_openai:
        service = LLMService(api_key="test-key", cache_enabled=False)
        service.client = AsyncMock()
        return service

@pytest.mark.asyncio
async def test_generate_dialogue_calls_openai(llm_service):
    # Arrange
    mock_response = AsyncMock()
    mock_response.choices = [AsyncMock()]
    mock_response.choices[0].message.content = '{"mentor_message": "Hello", "options": []}'
    mock_response.usage.total_tokens = 100
    llm_service.client.chat.completions.create = AsyncMock(return_value=mock_response)
    
    context = DialogueContext(
        session_id="test",
        mentor_id="marcus",
        conversation_history=[],
        context="first_meeting",
        current_sequence=1
    )
    
    # Act
    response = await llm_service.generate_dialogue(
        mentor_id="marcus",
        player_input="",
        context=context
    )
    
    # Assert
    assert response.mentor_message == "Hello"
    llm_service.client.chat.completions.create.assert_called_once()

@pytest.mark.asyncio
async def test_generate_dialogue_uses_cache(llm_service):
    # Arrange
    llm_service.cache_enabled = True
    cache_key = "test-key"
    cached_response = {
        "mentor_message": "Cached response",
        "options": [],
        "metadata": {}
    }
    llm_service.cache[cache_key] = cached_response
    
    # Act
    response = await llm_service.generate_dialogue(
        mentor_id="marcus",
        player_input="",
        context=DialogueContext(
            session_id="test",
            mentor_id="marcus",
            conversation_history=[],
            context="first_meeting",
            current_sequence=1
        )
    )
    
    # Assert
    assert response.mentor_message == "Cached response"
    assert response.metadata["cached"] is True
    llm_service.client.chat.completions.create.assert_not_called()
```

---

## Integration Testing

### API Integration Tests

**Test Framework:** pytest with FastAPI TestClient  
**Location:** `backend/tests/integration/`

#### Example: Authentication Flow

```python
# backend/tests/integration/test_auth.py

import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_register_user():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/api/auth/register", json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "securepassword123"
        })
        
        assert response.status_code == 201
        assert "access_token" in response.json()
        assert response.json()["user"]["username"] == "testuser"

@pytest.mark.asyncio
async def test_login_user():
    # First register
    async with AsyncClient(app=app, base_url="http://test") as client:
        await client.post("/api/auth/register", json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "securepassword123"
        })
        
        # Then login
        response = await client.post("/api/auth/login", json={
            "username": "testuser",
            "password": "securepassword123"
        })
        
        assert response.status_code == 200
        assert "access_token" in response.json()

@pytest.mark.asyncio
async def test_login_invalid_credentials():
    async with AsyncClient(app=app, base_url="http://test") as client:
        response = await client.post("/api/auth/login", json={
            "username": "nonexistent",
            "password": "wrongpassword"
        })
        
        assert response.status_code == 401
```

#### Example: Session Management Flow

```python
# backend/tests/integration/test_sessions.py

import pytest
from httpx import AsyncClient
from app.main import app

@pytest.fixture
async def authenticated_client():
    async with AsyncClient(app=app, base_url="http://test") as client:
        # Register and login
        await client.post("/api/auth/register", json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        })
        
        login_response = await client.post("/api/auth/login", json={
            "username": "testuser",
            "password": "password123"
        })
        
        token = login_response.json()["access_token"]
        client.headers = {"Authorization": f"Bearer {token}"}
        yield client

@pytest.mark.asyncio
async def test_create_session(authenticated_client):
    response = await authenticated_client.post("/api/sessions", json={
        "session_name": "My Test Journey"
    })
    
    assert response.status_code == 201
    assert response.json()["session_name"] == "My Test Journey"
    assert "id" in response.json()

@pytest.mark.asyncio
async def test_get_session(authenticated_client):
    # Create session
    create_response = await authenticated_client.post("/api/sessions", json={
        "session_name": "Test Session"
    })
    session_id = create_response.json()["id"]
    
    # Get session
    response = await authenticated_client.get(f"/api/sessions/{session_id}")
    
    assert response.status_code == 200
    assert response.json()["id"] == session_id
    assert response.json()["session_name"] == "Test Session"

@pytest.mark.asyncio
async def test_save_session(authenticated_client):
    # Create session
    create_response = await authenticated_client.post("/api/sessions")
    session_id = create_response.json()["id"]
    
    # Update session
    updated_state = {
        "currentMentor": "marcus",
        "dialogueState": {
            "currentSequence": 1,
            "lastMentorMessage": "Hello",
            "lastPlayerInput": "Hi"
        },
        "choices": []
    }
    
    response = await authenticated_client.put(
        f"/api/sessions/{session_id}",
        json={"game_state": updated_state}
    )
    
    assert response.status_code == 200
    assert response.json()["game_state"]["currentMentor"] == "marcus"
```

#### Example: Dialogue Flow

```python
# backend/tests/integration/test_dialogue.py

import pytest
from httpx import AsyncClient
from app.main import app
from unittest.mock import patch, AsyncMock

@pytest.fixture
async def authenticated_client():
    async with AsyncClient(app=app, base_url="http://test") as client:
        await client.post("/api/auth/register", json={
            "username": "testuser",
            "email": "test@example.com",
            "password": "password123"
        })
        login_response = await client.post("/api/auth/login", json={
            "username": "testuser",
            "password": "password123"
        })
        token = login_response.json()["access_token"]
        client.headers = {"Authorization": f"Bearer {token}"}
        yield client

@pytest.mark.asyncio
@patch('app.services.llm_service.LLMService.generate_dialogue')
async def test_start_dialogue(mock_llm, authenticated_client):
    # Create session
    session_response = await authenticated_client.post("/api/sessions")
    session_id = session_response.json()["id"]
    
    # Mock LLM response
    mock_llm.return_value = AsyncMock(
        mentor_message="I notice you've been seeking something.",
        options=[
            {"id": "opt1", "type": "guided", "text": "I'm searching for meaning"}
        ],
        sequence_number=1,
        metadata={"tokens_used": 100}
    )
    
    # Start dialogue
    response = await authenticated_client.post("/api/dialogue/start", json={
        "session_id": session_id,
        "mentor_id": "marcus",
        "context": "first_meeting"
    })
    
    assert response.status_code == 200
    assert "mentor_message" in response.json()
    assert len(response.json()["options"]) > 0

@pytest.mark.asyncio
@patch('app.services.llm_service.LLMService.generate_dialogue')
async def test_dialogue_respond(mock_llm, authenticated_client):
    # Create session and start dialogue
    session_response = await authenticated_client.post("/api/sessions")
    session_id = session_response.json()["id"]
    
    # Mock responses
    mock_llm.side_effect = [
        AsyncMock(
            mentor_message="Hello, traveler.",
            options=[{"id": "opt1", "type": "guided", "text": "Hello"}],
            sequence_number=1,
            metadata={}
        ),
        AsyncMock(
            mentor_message="That's a thoughtful answer.",
            options=[],
            sequence_number=2,
            metadata={}
        )
    ]
    
    # Start dialogue
    await authenticated_client.post("/api/dialogue/start", json={
        "session_id": session_id,
        "mentor_id": "marcus"
    })
    
    # Respond
    response = await authenticated_client.post("/api/dialogue/respond", json={
        "session_id": session_id,
        "mentor_id": "marcus",
        "player_input": "Hello, Marcus",
        "input_type": "guided",
        "choice_id": "opt1",
        "sequence_number": 1
    })
    
    assert response.status_code == 200
    assert response.json()["sequence_number"] == 2
```

---

## E2E Testing with Playwright

### Playwright Configuration

```typescript
// playwright.config.ts

import { defineConfig, devices } from '@playwright/test';

export default defineConfig({
  testDir: './e2e',
  fullyParallel: true,
  forbidOnly: !!process.env.CI,
  retries: process.env.CI ? 2 : 0,
  workers: process.env.CI ? 1 : undefined,
  reporter: 'html',
  
  use: {
    baseURL: 'http://localhost:3000',
    trace: 'on-first-retry',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },

  projects: [
    {
      name: 'chromium',
      use: { ...devices['Desktop Chrome'] },
    },
    {
      name: 'firefox',
      use: { ...devices['Desktop Firefox'] },
    },
    {
      name: 'webkit',
      use: { ...devices['Desktop Safari'] },
    },
  ],

  webServer: {
    command: 'npm run dev',
    url: 'http://localhost:3000',
    reuseExistingServer: !process.env.CI,
  },
});
```

### Test Helpers and Utilities

```typescript
// e2e/helpers/auth.ts

import { Page } from '@playwright/test';

export async function loginUser(page: Page, username: string = 'testuser', password: string = 'password123') {
  await page.goto('/login');
  await page.fill('[name="username"]', username);
  await page.fill('[name="password"]', password);
  await page.click('button[type="submit"]');
  await page.waitForURL('/menu');
}

export async function registerUser(page: Page, username: string, email: string, password: string) {
  await page.goto('/register');
  await page.fill('[name="username"]', username);
  await page.fill('[name="email"]', email);
  await page.fill('[name="password"]', password);
  await page.fill('[name="confirmPassword"]', password);
  await page.click('button[type="submit"]');
  await page.waitForURL('/menu');
}
```

```typescript
// e2e/helpers/dialogue.ts

import { Page } from '@playwright/test';

export async function startDialogue(page: Page, mentorId: string = 'marcus') {
  await page.click(`text=Start Conversation`);
  await page.waitForSelector('.mentor-message', { state: 'visible' });
}

export async function selectChoice(page: Page, choiceText: string) {
  await page.click(`text=${choiceText}`);
  await page.waitForSelector('.dialogue-history', { timeout: 10000 });
}
```

### Phase 1 E2E Test Scenarios

#### Test 1: Complete User Registration and Login Flow

```typescript
// e2e/auth.spec.ts

import { test, expect } from '@playwright/test';
import { registerUser, loginUser } from './helpers/auth';

test.describe('Authentication Flow', () => {
  test('user can register and login', async ({ page }) => {
    // Register
    await page.goto('/register');
    await page.fill('[name="username"]', 'newuser');
    await page.fill('[name="email"]', 'newuser@example.com');
    await page.fill('[name="password"]', 'password123');
    await page.fill('[name="confirmPassword"]', 'password123');
    await page.click('button[type="submit"]');
    
    // Should redirect to main menu
    await expect(page).toHaveURL('/menu');
    await expect(page.locator('text=Welcome back')).toBeVisible();
  });

  test('user can login with existing credentials', async ({ page }) => {
    await loginUser(page, 'testuser', 'password123');
    
    await expect(page).toHaveURL('/menu');
    await expect(page.locator('text=Welcome back')).toBeVisible();
  });

  test('login fails with invalid credentials', async ({ page }) => {
    await page.goto('/login');
    await page.fill('[name="username"]', 'wronguser');
    await page.fill('[name="password"]', 'wrongpass');
    await page.click('button[type="submit"]');
    
    await expect(page.locator('text=Invalid credentials')).toBeVisible();
    await expect(page).toHaveURL('/login');
  });
});
```

#### Test 2: Session Management Flow

```typescript
// e2e/sessions.spec.ts

import { test, expect } from '@playwright/test';
import { loginUser } from './helpers/auth';

test.describe('Session Management', () => {
  test.beforeEach(async ({ page }) => {
    await loginUser(page);
  });

  test('user can create a new session', async ({ page }) => {
    await page.click('text=Start New Journey');
    
    // Should navigate to game screen
    await expect(page).toHaveURL(/\/game\/.+/);
    await expect(page.locator('text=Marcus')).toBeVisible();
  });

  test('user can see existing sessions', async ({ page }) => {
    // Create a session first
    await page.click('text=Start New Journey');
    await page.click('[aria-label="Menu"]');
    
    // Should see session in list
    await expect(page.locator('text=My First Journey')).toBeVisible();
  });

  test('user can continue existing session', async ({ page }) => {
    // Create session
    await page.click('text=Start New Journey');
    await page.click('[aria-label="Menu"]');
    
    // Continue session
    await page.click('text=Continue');
    
    await expect(page).toHaveURL(/\/game\/.+/);
  });

  test('user can delete a session', async ({ page }) => {
    // Create session
    await page.click('text=Start New Journey');
    await page.click('[aria-label="Menu"]');
    
    // Delete session
    await page.click('text=Delete');
    await page.click('text=Confirm');
    
    // Session should be removed
    await expect(page.locator('text=My First Journey')).not.toBeVisible();
  });
});
```

#### Test 3: Complete Dialogue Flow

```typescript
// e2e/dialogue.spec.ts

import { test, expect } from '@playwright/test';
import { loginUser } from './helpers/auth';
import { startDialogue, selectChoice } from './helpers/dialogue';

test.describe('Dialogue System', () => {
  test.beforeEach(async ({ page }) => {
    await loginUser(page);
    await page.click('text=Start New Journey');
  });

  test('user can start a dialogue with Marcus', async ({ page }) => {
    await startDialogue(page);
    
    // Verify mentor message appears
    await expect(page.locator('.mentor-message')).toBeVisible();
    await expect(page.locator('.mentor-message')).toContainText(/I notice|seeking|brings you/);
    
    // Verify choice options appear
    await expect(page.locator('.choice-option')).toHaveCount(3);
  });

  test('user can select a choice and receive response', async ({ page }) => {
    await startDialogue(page);
    
    // Wait for choices to appear
    await page.waitForSelector('.choice-option');
    
    // Select first choice
    const firstChoice = page.locator('.choice-option').first();
    const choiceText = await firstChoice.textContent();
    await firstChoice.click();
    
    // Verify choice appears in history
    await expect(page.locator('.dialogue-history')).toContainText(choiceText || '');
    
    // Wait for mentor response
    await page.waitForSelector('.mentor-message', { state: 'visible' });
    
    // Verify new response appears
    const mentorMessages = page.locator('.dialogue-history .mentor-message');
    await expect(mentorMessages).toHaveCount(2); // Initial + response
  });

  test('dialogue history scrolls automatically', async ({ page }) => {
    await startDialogue(page);
    
    // Make multiple choices
    for (let i = 0; i < 3; i++) {
      await page.waitForSelector('.choice-option');
      await page.locator('.choice-option').first().click();
      await page.waitForTimeout(2000); // Wait for response
    }
    
    // Verify scroll position is at bottom
    const historyContainer = page.locator('.dialogue-history');
    const scrollTop = await historyContainer.evaluate(el => el.scrollTop);
    const scrollHeight = await historyContainer.evaluate(el => el.scrollHeight);
    const clientHeight = await historyContainer.evaluate(el => el.clientHeight);
    
    expect(scrollTop + clientHeight).toBeGreaterThanOrEqual(scrollHeight - 10);
  });

  test('loading state shows during LLM response', async ({ page }) => {
    await startDialogue(page);
    
    // Select choice
    await page.locator('.choice-option').first().click();
    
    // Verify loading indicator appears
    await expect(page.locator('text=Marcus is thinking')).toBeVisible();
    
    // Verify choices are disabled
    await expect(page.locator('.choice-option')).toHaveCount(0);
    
    // Wait for response
    await page.waitForSelector('.mentor-message', { state: 'visible', timeout: 15000 });
    
    // Verify loading indicator disappears
    await expect(page.locator('text=Marcus is thinking')).not.toBeVisible();
  });
});
```

#### Test 4: Save and Load Game State

```typescript
// e2e/save-load.spec.ts

import { test, expect } from '@playwright/test';
import { loginUser } from './helpers/auth';
import { startDialogue, selectChoice } from './helpers/dialogue';

test.describe('Save and Load', () => {
  test('user can save game state', async ({ page }) => {
    await loginUser(page);
    await page.click('text=Start New Journey');
    await startDialogue(page);
    
    // Make a choice
    await page.locator('.choice-option').first().click();
    await page.waitForSelector('.mentor-message', { timeout: 15000 });
    
    // Save game
    await page.click('[aria-label="Save"]');
    
    // Verify save confirmation
    await expect(page.locator('text=Saved')).toBeVisible();
  });

  test('user can load saved game state', async ({ page }) => {
    await loginUser(page);
    
    // Create and save a session
    await page.click('text=Start New Journey');
    await startDialogue(page);
    await page.locator('.choice-option').first().click();
    await page.waitForSelector('.mentor-message', { timeout: 15000 });
    await page.click('[aria-label="Save"]');
    await page.click('[aria-label="Menu"]');
    
    // Load session
    await page.click('text=Continue');
    
    // Verify dialogue history is restored
    await expect(page.locator('.dialogue-history')).toBeVisible();
    const messageCount = await page.locator('.dialogue-history .message').count();
    expect(messageCount).toBeGreaterThan(0);
  });
});
```

#### Test 5: Error Handling

```typescript
// e2e/errors.spec.ts

import { test, expect } from '@playwright/test';
import { loginUser } from './helpers/auth';

test.describe('Error Handling', () => {
  test('handles network errors gracefully', async ({ page, context }) => {
    await loginUser(page);
    await page.click('text=Start New Journey');
    
    // Simulate network failure
    await context.route('**/api/dialogue/**', route => route.abort());
    
    await page.click('text=Start Conversation');
    
    // Verify error message appears
    await expect(page.locator('text=Failed to start dialogue')).toBeVisible();
    await expect(page.locator('text=Retry')).toBeVisible();
  });

  test('handles LLM timeout', async ({ page, context }) => {
    await loginUser(page);
    await page.click('text=Start New Journey');
    await page.click('text=Start Conversation');
    
    // Simulate slow LLM response
    await context.route('**/api/dialogue/respond', route => {
      setTimeout(() => route.continue(), 20000); // 20 second delay
    });
    
    await page.locator('.choice-option').first().click();
    
    // Should show timeout error
    await expect(page.locator('text=Request timed out')).toBeVisible({ timeout: 25000 });
  });
});
```

---

## LLM Mocking Strategy

### Mock Service Worker (MSW) for Frontend

```typescript
// frontend/src/mocks/handlers.ts

import { http, HttpResponse } from 'msw';

export const handlers = [
  // Mock dialogue start
  http.post('http://localhost:8000/api/dialogue/start', async ({ request }) => {
    const body = await request.json();
    
    return HttpResponse.json({
      dialogue_id: 'mock-dialogue-1',
      mentor_message: "I notice you've been seeking something. Tell me, what brings you here?",
      options: [
        {
          id: 'opt_1',
          type: 'guided',
          text: "I'm searching for meaning in my life",
          description: "Share your existential search"
        },
        {
          id: 'opt_2',
          type: 'guided',
          text: "I don't know why I'm here",
          description: "Express uncertainty"
        }
      ],
      sequence_number: 1,
      metadata: {
        mentor_id: body.mentor_id,
        tokens_used: 150,
        cached: false
      }
    });
  }),

  // Mock dialogue respond
  http.post('http://localhost:8000/api/dialogue/respond', async ({ request }) => {
    const body = await request.json();
    
    // Return contextual response based on player input
    let responseMessage = "That's an interesting perspective.";
    
    if (body.player_input?.includes('control')) {
      responseMessage = "You speak of control. But tell me, what truly lies within your control?";
    } else if (body.player_input?.includes('meaning')) {
      responseMessage = "The search for meaning is itself meaningful. What do you seek to control in this search?";
    }
    
    return HttpResponse.json({
      dialogue_id: 'mock-dialogue-2',
      mentor_message: responseMessage,
      options: [
        {
          id: 'opt_3',
          type: 'guided',
          text: 'I control my actions and choices',
          description: 'Focus on personal agency'
        },
        {
          id: 'opt_4',
          type: 'guided',
          text: 'I control very little',
          description: 'Express powerlessness'
        }
      ],
      sequence_number: body.sequence_number + 1,
      metadata: {
        mentor_id: body.mentor_id,
        tokens_used: 180,
        cached: false,
        response_time_ms: 500
      }
    });
  }),
];
```

```typescript
// frontend/src/mocks/browser.ts

import { setupWorker } from 'msw/browser';
import { handlers } from './handlers';

export const worker = setupWorker(...handlers);
```

### Backend LLM Mocking

```python
# backend/tests/fixtures/llm_mock.py

import pytest
from unittest.mock import AsyncMock, MagicMock
from app.services.llm_service import LLMService

@pytest.fixture
def mock_openai_response():
    """Create a mock OpenAI API response"""
    mock_response = AsyncMock()
    mock_response.choices = [MagicMock()]
    mock_response.choices[0].message.content = '{"mentor_message": "Hello, traveler.", "options": []}'
    mock_response.usage.total_tokens = 100
    return mock_response

@pytest.fixture
def mock_llm_service(mock_openai_response):
    """Create a mocked LLM service"""
    service = AsyncMock(spec=LLMService)
    service.generate_dialogue = AsyncMock(return_value=MagicMock(
        mentor_message="Hello, traveler.",
        options=[],
        sequence_number=1,
        metadata={"tokens_used": 100}
    ))
    return service
```

---

## Test Data Management

### Test Factories

```python
# backend/tests/factories.py

import factory
from faker import Faker
from app.models.user import User
from app.models.session import GameSession

fake = Faker()

class UserFactory(factory.Factory):
    class Meta:
        model = User
    
    username = factory.LazyFunction(lambda: fake.user_name())
    email = factory.LazyFunction(lambda: fake.email())
    password_hash = factory.LazyFunction(lambda: "$2b$12$" + fake.sha256())

class GameSessionFactory(factory.Factory):
    class Meta:
        model = GameSession
    
    session_name = factory.LazyFunction(lambda: fake.sentence(nb_words=3))
    game_state = factory.LazyFunction(lambda: {
        "currentMentor": None,
        "dialogueState": {
            "currentSequence": 0,
            "lastMentorMessage": None,
            "lastPlayerInput": None
        },
        "choices": []
    })
```

### Test Database Setup

```python
# backend/tests/conftest.py

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database.base import Base
from app.database.session import get_db

TEST_DATABASE_URL = "postgresql://test:test@localhost:5432/arth_test"

@pytest.fixture(scope="session")
def db_engine():
    engine = create_engine(TEST_DATABASE_URL)
    Base.metadata.create_all(engine)
    yield engine
    Base.metadata.drop_all(engine)

@pytest.fixture
def db_session(db_engine):
    connection = db_engine.connect()
    transaction = connection.begin()
    session = sessionmaker(bind=connection)()
    
    yield session
    
    session.close()
    transaction.rollback()
    connection.close()

@pytest.fixture
def client(db_session):
    from app.main import app
    app.dependency_overrides[get_db] = lambda: db_session
    
    from httpx import AsyncClient
    with AsyncClient(app=app, base_url="http://test") as client:
        yield client
    
    app.dependency_overrides.clear()
```

---

## Performance Testing

### API Performance Tests

```python
# backend/tests/performance/test_api_performance.py

import pytest
import time
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_dialogue_response_time():
    """Dialogue API should respond within 5 seconds"""
    async with AsyncClient(app=app, base_url="http://test") as client:
        start_time = time.time()
        
        response = await client.post("/api/dialogue/start", json={
            "session_id": "test-session",
            "mentor_id": "marcus"
        })
        
        elapsed_time = time.time() - start_time
        
        assert response.status_code == 200
        assert elapsed_time < 5.0, f"Response took {elapsed_time}s, expected < 5s"
```

### Frontend Performance Tests

```typescript
// e2e/performance.spec.ts

import { test, expect } from '@playwright/test';

test.describe('Performance', () => {
  test('page loads within 3 seconds', async ({ page }) => {
    const startTime = Date.now();
    await page.goto('/');
    const loadTime = Date.now() - startTime;
    
    expect(loadTime).toBeLessThan(3000);
  });

  test('dialogue response appears within 10 seconds', async ({ page }) => {
    await page.goto('/game');
    await page.click('text=Start Conversation');
    
    const startTime = Date.now();
    await page.waitForSelector('.mentor-message', { state: 'visible' });
    const responseTime = Date.now() - startTime;
    
    expect(responseTime).toBeLessThan(10000);
  });
});
```

---

## Accessibility Testing

### Playwright Accessibility Tests

```typescript
// e2e/accessibility.spec.ts

import { test, expect } from '@playwright/test';
import AxeBuilder from '@axe-core/playwright';

test.describe('Accessibility', () => {
  test('login page should have no accessibility violations', async ({ page }) => {
    await page.goto('/login');
    
    const accessibilityScanResults = await new AxeBuilder({ page })
      .analyze();
    
    expect(accessibilityScanResults.violations).toEqual([]);
  });

  test('game screen should be keyboard navigable', async ({ page }) => {
    await page.goto('/game');
    
    // Tab through interactive elements
    await page.keyboard.press('Tab');
    const focusedElement = await page.evaluate(() => document.activeElement?.tagName);
    expect(['BUTTON', 'INPUT', 'A']).toContain(focusedElement);
  });

  test('dialogue choices should be accessible via keyboard', async ({ page }) => {
    await page.goto('/game');
    await page.click('text=Start Conversation');
    await page.waitForSelector('.choice-option');
    
    // Navigate to first choice with Tab
    await page.keyboard.press('Tab');
    await page.keyboard.press('Enter');
    
    // Should select the choice
    await expect(page.locator('.dialogue-history')).toContainText(/I|control|meaning/);
  });
});
```

---

## CI/CD Integration

### GitHub Actions Workflow

```yaml
# .github/workflows/test.yml

name: Test Suite

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main, develop]

jobs:
  unit-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      
      - name: Install frontend dependencies
        run: cd frontend && npm ci
      
      - name: Run frontend unit tests
        run: cd frontend && npm run test:unit
      
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install backend dependencies
        run: cd backend && pip install -r requirements.txt
      
      - name: Run backend unit tests
        run: cd backend && pytest tests/unit -v --cov=app --cov-report=xml

  integration-tests:
    runs-on: ubuntu-latest
    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_DB: arth_test
          POSTGRES_USER: test
          POSTGRES_PASSWORD: test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
    
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: cd backend && pip install -r requirements.txt
      
      - name: Run integration tests
        run: cd backend && pytest tests/integration -v
        env:
          DATABASE_URL: postgresql://test:test@localhost:5432/arth_test

  e2e-tests:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Setup Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
      
      - name: Install dependencies
        run: |
          cd frontend && npm ci
          cd ../backend && pip install -r requirements.txt
      
      - name: Install Playwright
        run: cd frontend && npx playwright install --with-deps
      
      - name: Start backend server
        run: cd backend && uvicorn app.main:app --host 0.0.0.0 &
      
      - name: Start frontend server
        run: cd frontend && npm run dev &
      
      - name: Wait for servers
        run: |
          sleep 10
          curl --retry 10 --retry-delay 2 http://localhost:8000/health || exit 1
          curl --retry 10 --retry-delay 2 http://localhost:3000 || exit 1
      
      - name: Run E2E tests
        run: cd frontend && npx playwright test
      
      - name: Upload test results
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: playwright-report
          path: frontend/playwright-report/
```

---

## Test Coverage Goals

### Phase 1 Coverage Targets

- **Unit Tests:** 70% code coverage
  - Core game logic: 90%+
  - UI components: 60%+
  - Services: 80%+
  - Utilities: 90%+

- **Integration Tests:** All critical API endpoints
  - Authentication: 100%
  - Session management: 100%
  - Dialogue system: 100%

- **E2E Tests:** All user flows
  - Registration/Login: ✓
  - Session create/load/save: ✓
  - Complete dialogue flow: ✓
  - Error handling: ✓

### Coverage Reporting

```bash
# Frontend coverage
npm run test:coverage

# Backend coverage
pytest --cov=app --cov-report=html --cov-report=term
```

---

## Phase 1 Test Scenarios

### Critical Test Scenarios Checklist

#### Authentication
- [ ] User can register with valid credentials
- [ ] User cannot register with duplicate username/email
- [ ] User can login with correct credentials
- [ ] User cannot login with incorrect credentials
- [ ] JWT token is generated and stored correctly
- [ ] Protected routes require authentication

#### Session Management
- [ ] User can create a new game session
- [ ] User can list all their sessions
- [ ] User can load an existing session
- [ ] User can save game state
- [ ] User can delete a session
- [ ] Session data persists across page reloads

#### Dialogue System
- [ ] User can start dialogue with Marcus
- [ ] Mentor message appears after starting dialogue
- [ ] Choice options are displayed correctly
- [ ] User can select a choice
- [ ] Mentor responds after choice selection
- [ ] Dialogue history displays correctly
- [ ] Multiple dialogue exchanges work correctly
- [ ] Loading states appear during LLM calls

#### Error Handling
- [ ] Network errors are handled gracefully
- [ ] LLM timeout errors are handled
- [ ] Invalid input is rejected with clear messages
- [ ] 404 errors show appropriate messages
- [ ] 500 errors show appropriate messages

#### Performance
- [ ] Page load time < 3 seconds
- [ ] Dialogue API response < 10 seconds
- [ ] Save operation < 1 second
- [ ] No memory leaks during extended play

#### Accessibility
- [ ] All pages pass WCAG 2.1 AA
- [ ] Keyboard navigation works
- [ ] Screen reader compatible
- [ ] Focus indicators visible

---

## Conclusion

This test strategy provides:

1. **Comprehensive Coverage:** Unit, integration, and E2E tests
2. **Playwright E2E Testing:** Reliable browser automation
3. **LLM Mocking:** Fast, reliable tests without API costs
4. **CI/CD Integration:** Automated testing in pipelines
5. **Performance Validation:** Response time monitoring
6. **Accessibility Testing:** WCAG compliance verification

**Next Steps:**
1. Set up test infrastructure
2. Write tests alongside code
3. Integrate into CI/CD pipeline
4. Monitor test coverage
5. Refine based on feedback

---

**Document Version:** 1.0  
**Last Updated:** November 2025  
**Status:** Ready for Implementation

