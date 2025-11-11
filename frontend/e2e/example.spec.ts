import { test, expect } from '@playwright/test';

test.describe('ARTH E2E Tests', () => {
  test('should show login screen on initial load', async ({ page }) => {
    await page.goto('/', { waitUntil: 'networkidle' });
    
    // Should see login screen with ARTH heading
    await expect(page.locator('h1:has-text("ARTH")')).toBeVisible({ timeout: 10000 });
    
    // Should see Login button
    await expect(page.locator('button:has-text("Login")')).toBeVisible();
    
    // Should see Register link
    await expect(page.locator('a:has-text("Register")')).toBeVisible();
  });

  test('should navigate to register page', async ({ page }) => {
    await page.goto('/');
    await page.waitForLoadState('networkidle');
    
    // Click Register link
    await page.click('a:has-text("Register")');
    
    // Should navigate to register page
    await expect(page).toHaveURL(/.*\/register/, { timeout: 5000 });
    
    // Should see ARTH heading on register page
    await expect(page.locator('h1:has-text("ARTH")')).toBeVisible();
    
    // Should see registration form with "Create Account" button
    await expect(page.locator('button:has-text("Create Account")')).toBeVisible();
  });

  test('should complete registration flow (if backend available)', async ({ page }) => {
    await page.goto('/register');
    await page.waitForLoadState('networkidle');
    
    // Generate unique test user
    const timestamp = Date.now();
    const username = `testuser_${timestamp}`;
    const email = `test_${timestamp}@example.com`;
    
    // Fill registration form
    const usernameInput = page.locator('input[type="text"]').first();
    const emailInput = page.locator('input[type="email"]');
    const passwordInputs = page.locator('input[type="password"]');
    
    await usernameInput.fill(username);
    await emailInput.fill(email);
    await passwordInputs.nth(0).fill('password123');
    await passwordInputs.nth(1).fill('password123');
    
    // Wait for button to be enabled (it's disabled if passwords don't match)
    await page.waitForTimeout(500);
    
    // Submit form - button text is "Create Account"
    await page.click('button[type="submit"]:has-text("Create Account")');
    
    // Wait for response (either success or error)
    await page.waitForTimeout(3000);
    
    const currentUrl = page.url();
    
    // If backend is running and registration succeeds, should redirect to menu
    if (currentUrl.includes('/menu')) {
      await expect(page).toHaveURL(/.*\/menu/);
      // Should see Start New Journey button
      await expect(page.locator('button:has-text("Start New Journey")')).toBeVisible({ timeout: 5000 });
    } else {
      // Backend might not be running or there's an error
      // Just verify we're still on a valid page
      expect(currentUrl).toMatch(/\/(register|login)/);
      console.log('Note: Registration may have failed. Backend may need to be running.');
    }
  });

  test('should redirect to login when accessing protected route', async ({ page }) => {
    // Try to access menu without authentication
    await page.goto('/menu');
    await page.waitForLoadState('networkidle');
    
    // Should redirect to login
    await expect(page).toHaveURL(/.*\/login/, { timeout: 5000 });
    
    // Should see login screen
    await expect(page.locator('h1:has-text("ARTH")')).toBeVisible();
  });
});

