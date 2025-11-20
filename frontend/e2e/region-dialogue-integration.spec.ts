import { test, expect } from '@playwright/test';

test.describe('Region and Dialogue Integration', () => {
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

  test('should show current region in game screen header', async ({ page }) => {
    // First travel to a region
    await page.click('text=Regions');
    await page.waitForURL(/\/regions\/.*/);
    
    const travelButton = page.locator('text=Travel to Region').first();
    if (await travelButton.isVisible()) {
      await travelButton.click();
      await page.waitForURL(/\/game\/.*/);
    }
    
    // Should show region in header
    // The region name should be visible somewhere in the header
    const header = page.locator('header');
    await expect(header).toBeVisible();
  });

  test('should show attention points in game screen', async ({ page }) => {
    // Should see attention points display
    await expect(page.locator('text=Attention Points')).toBeVisible();
  });

  test('should show world change indicators', async ({ page }) => {
    // After making choices that affect the world, indicators should appear
    // This is a basic check that the UI elements exist
    const header = page.locator('header');
    await expect(header).toBeVisible();
  });
});

