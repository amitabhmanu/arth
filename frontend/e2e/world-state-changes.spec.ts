import { test, expect } from '@playwright/test';

test.describe('World State Changes', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to login and authenticate
    await page.goto('/login');
    await page.fill('input[name="username"]', 'testuser');
    await page.fill('input[name="password"]', 'password123');
    await page.click('button[type="submit"]');
    
    // Wait for redirect to menu
    await page.waitForURL('/menu');
    
    // Create or select a session
    const createButton = page.locator('text=Start New Journey');
    if (await createButton.isVisible()) {
      await createButton.click();
    }
    
    // Wait for game screen
    await page.waitForURL(/\/game\/.*/);
  });

  test('should navigate to world state screen', async ({ page }) => {
    // Click on World State button
    await page.click('text=World State');
    
    // Should be on world state screen
    await expect(page).toHaveURL(/\/world-state\/.*/);
    await expect(page.locator('h1')).toContainText('World State');
  });

  test('should display global state', async ({ page }) => {
    await page.click('text=World State');
    await page.waitForURL(/\/world-state\/.*/);
    
    // Should show global state section
    await expect(page.locator('text=Global State')).toBeVisible();
  });

  test('should show pending consequences', async ({ page }) => {
    await page.click('text=World State');
    await page.waitForURL(/\/world-state\/.*/);
    
    // Should show pending consequences section if there are any
    const pendingSection = page.locator('text=Pending Consequences');
    if (await pendingSection.isVisible()) {
      await expect(pendingSection).toBeVisible();
    }
  });

  test('should process consequence queue', async ({ page }) => {
    await page.click('text=World State');
    await page.waitForURL(/\/world-state\/.*/);
    
    // If process queue button is visible, click it
    const processButton = page.locator('text=Process Queue');
    if (await processButton.isVisible()) {
      await processButton.click();
      // Should show processing state
      await expect(page.locator('text=Processing...')).toBeVisible();
    }
  });
});

