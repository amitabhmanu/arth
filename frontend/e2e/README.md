# ARTH E2E Test Suite

This directory contains end-to-end tests for the ARTH application using Playwright.

## Test Files

### `capability-audit.spec.ts`
**Comprehensive test suite** that verifies all capabilities documented in `FRONTEND_CAPABILITY_AUDIT.md`:

- ✅ Phase 1: Authentication & Core Setup
- ✅ Phase 2: Multiple Mentors (3 mentors), Relationships, Profile
- ✅ Phase 3: Regions, Time Management, World State
- ✅ Phase 4: Journal, Insights, Synthesis Crisis, Reasoning Analysis
- ✅ Navigation & Route Verification
- ✅ Main Menu Features
- ✅ Backend API Integration

### Other Test Files
- `example.spec.ts` - Basic authentication tests
- `journal-entry.spec.ts` - Journal system tests
- `insights-generation.spec.ts` - Insights system tests
- `synthesis-crisis.spec.ts` - Synthesis crisis tests
- `reasoning-analysis.spec.ts` - Reasoning analysis tests
- `mentor-switching.spec.ts` - Mentor switching tests
- `relationship-progression.spec.ts` - Relationship system tests
- `profile-tracking.spec.ts` - Profile tracking tests
- `region-navigation.spec.ts` - Region navigation tests
- `time-management.spec.ts` - Time management tests
- `world-state-changes.spec.ts` - World state tests

## Running Tests

### Prerequisites
1. **Backend must be running** on `http://localhost:8000`
2. **Frontend dev server** will be started automatically by Playwright
3. **Database** must be set up and accessible

### Run All Tests
```bash
npm run test:e2e
```

### Run Specific Test File
```bash
npx playwright test capability-audit
```

### Run Tests in UI Mode
```bash
npm run test:e2e:ui
```

### Run Tests in Headed Mode
```bash
npx playwright test --headed
```

### Run Tests with Debug
```bash
npx playwright test --debug
```

## Test Structure

### Capability Audit Test Suite
The `capability-audit.spec.ts` file is organized into test suites:

1. **Phase 1: Authentication & Core Setup**
   - Login screen display
   - User registration
   - Session creation

2. **Phase 2: Multiple Mentors & Relationships**
   - Mentor selection (3 mentors)
   - Relationships screen
   - Profile screen

3. **Phase 3: Regions, Time, World State**
   - Regions selection
   - Time management
   - World state

4. **Phase 4: Journal, Insights, Synthesis**
   - Journal system
   - Insights system
   - Synthesis crisis

5. **Navigation & Route Verification**
   - Game screen navigation buttons
   - All routes accessibility

6. **Main Menu Features**
   - Feature display verification

7. **Backend API Integration**
   - API endpoint verification

## Test Helpers

The `test-helpers.ts` file provides utility functions:

- `generateTestUser()` - Generate unique test credentials
- `waitForApiCalls()` - Wait for API calls to complete
- `login()` - Login helper
- `register()` - Registration helper
- `createSession()` - Create game session helper
- `navigateToScreen()` - Navigate and verify screen
- `verifyMentorsDisplayed()` - Verify mentors are displayed
- `verifyGameScreenNavigation()` - Verify navigation buttons

## Configuration

Playwright configuration is in `playwright.config.ts`:

- **Base URL**: `http://localhost:5173`
- **Timeout**: 30 seconds per test
- **Web Server**: Automatically starts `npm run dev`
- **Browser**: Chromium (Desktop Chrome)

## Test Data

Tests use dynamically generated test users to avoid conflicts:
- Username: `test_audit_{timestamp}`
- Email: `test_audit_{timestamp}@example.com`
- Password: `TestPassword123!`

## Expected Results

When all tests pass, you should see:

```
✅ Phase 1: Authentication - VERIFIED
✅ Phase 2: Multiple Mentors (3) - VERIFIED
✅ Phase 2: Relationships & Profile - VERIFIED
✅ Phase 3: Regions, Time, World State - VERIFIED
✅ Phase 4: Journal System - VERIFIED
✅ Phase 4: Insights System - VERIFIED
✅ Phase 4: Synthesis Crisis - VERIFIED
✅ Navigation: All routes accessible - VERIFIED
✅ Main Menu: All features present - VERIFIED
```

## Troubleshooting

### Tests Fail with "Backend not running"
- Ensure backend is running on `http://localhost:8000`
- Check backend health: `curl http://localhost:8000/health`

### Tests Fail with "Session not found"
- Tests create sessions automatically
- If persistent, check database connection

### Tests Timeout
- Increase timeout in `playwright.config.ts`
- Check network connectivity
- Verify frontend dev server starts correctly

### Port Already in Use
- Kill process on port 5173: `lsof -ti:5173 | xargs kill` (Mac/Linux)
- Or change port in `playwright.config.ts`

## CI/CD Integration

For CI/CD, set environment variable:
```bash
CI=true npm run test:e2e
```

This will:
- Use 2 retries
- Run with 1 worker (sequential)
- Not reuse existing server

