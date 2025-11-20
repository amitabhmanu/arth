/**
 * Test Helpers for ARTH E2E Tests
 * 
 * Utility functions to assist with E2E testing
 */

import { Page } from '@playwright/test';

/**
 * Generate unique test user credentials
 */
export function generateTestUser() {
  const timestamp = Date.now();
  return {
    username: `test_user_${timestamp}`,
    email: `test_${timestamp}@example.com`,
    password: 'TestPassword123!'
  };
}

/**
 * Wait for API calls to complete
 */
export async function waitForApiCalls(page: Page, timeout = 5000) {
  await page.waitForLoadState('networkidle');
  await page.waitForTimeout(1000); // Additional buffer
}

/**
 * Login with credentials
 */
export async function login(page: Page, username: string, password: string) {
  await page.goto('/login');
  await waitForApiCalls(page);
  
  await page.locator('input[type="text"]').first().fill(username);
  await page.locator('input[type="password"]').fill(password);
  await page.click('button:has-text("Login")');
  
  await page.waitForTimeout(3000);
  return page.url().includes('/menu');
}

/**
 * Register a new user
 */
export async function register(page: Page, user: { username: string; email: string; password: string }) {
  await page.goto('/register');
  await waitForApiCalls(page);
  
  const usernameInput = page.locator('input[type="text"]').first();
  const emailInput = page.locator('input[type="email"]');
  const passwordInputs = page.locator('input[type="password"]');
  
  await usernameInput.fill(user.username);
  await emailInput.fill(user.email);
  await passwordInputs.nth(0).fill(user.password);
  await passwordInputs.nth(1).fill(user.password);
  
  await page.waitForTimeout(500);
  await page.click('button[type="submit"]:has-text("Create Account")');
  
  await page.waitForTimeout(3000);
  return page.url().includes('/menu');
}

/**
 * Create a new game session
 */
export async function createSession(page: Page): Promise<string | null> {
  await page.goto('/menu');
  await waitForApiCalls(page);
  
  const startButton = page.locator('button:has-text("Start New Journey")');
  if (await startButton.count() === 0) {
    return null;
  }
  
  await startButton.click();
  await page.waitForTimeout(2000);
  
  const url = page.url();
  const match = url.match(/\/game\/([^\/]+)/);
  return match ? match[1] : null;
}

/**
 * Navigate to a screen and verify it loads
 */
export async function navigateToScreen(
  page: Page,
  sessionId: string,
  screen: string,
  expectedPath: string
): Promise<boolean> {
  try {
    await page.goto(`/${screen}/${sessionId}`, { waitUntil: 'networkidle', timeout: 10000 });
    await page.waitForTimeout(1000);
    return page.url().includes(expectedPath);
  } catch (error) {
    console.error(`Failed to navigate to ${screen}:`, error);
    return false;
  }
}

/**
 * Verify all mentors are displayed
 */
export async function verifyMentorsDisplayed(page: Page): Promise<{ count: number; names: string[] }> {
  const mentorNames = ['Marcus', 'Kenji', 'Sage'];
  const found: string[] = [];
  
  for (const name of mentorNames) {
    const element = page.locator(`text=${name}`);
    if (await element.count() > 0) {
      found.push(name);
    }
  }
  
  return {
    count: found.length,
    names: found
  };
}

/**
 * Verify navigation buttons in game screen
 */
export async function verifyGameScreenNavigation(page: Page): Promise<string[]> {
  const expectedButtons = [
    'Regions',
    'Switch Mentor',
    'Relationships',
    'Profile',
    'World State',
    'Journal',
    'Insights'
  ];
  
  const found: string[] = [];
  
  for (const buttonText of expectedButtons) {
    const button = page.locator(`button:has-text("${buttonText}")`);
    if (await button.count() > 0) {
      found.push(buttonText);
    }
  }
  
  return found;
}

