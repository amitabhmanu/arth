import { test, expect } from '@playwright/test';

test.describe('Region Navigation', () => {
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

  test('should navigate to region selection screen', async ({ page }) => {
    // Click on Regions button
    await page.click('text=Regions');
    
    // Should be on region selection screen
    await expect(page).toHaveURL(/\/regions\/.*/);
    await expect(page.locator('h1')).toContainText('World Map');
  });

  test('should display all regions', async ({ page }) => {
    await page.click('text=Regions');
    await page.waitForURL(/\/regions\/.*/);
    
    // Should see all three regions
    await expect(page.locator('text=Mountain Monasteries')).toBeVisible();
    await expect(page.locator('text=Coastal Trade Cities')).toBeVisible();
    await expect(page.locator('text=Open Grasslands')).toBeVisible();
  });

  test('should travel to a region', async ({ page }) => {
    await page.click('text=Regions');
    await page.waitForURL(/\/regions\/.*/);
    
    // Click on a region card
    await page.click('text=Mountain Monasteries');
    
    // Click travel button
    const travelButton = page.locator('text=Travel to Region');
    if (await travelButton.isVisible()) {
      await travelButton.click();
      
      // Should navigate back to game screen
      await page.waitForURL(/\/game\/.*/);
      
      // Should show current region in header
      await expect(page.locator('text=Mountain Monasteries')).toBeVisible();
    }
  });

  test('should show attention point cost for travel', async ({ page }) => {
    await page.click('text=Regions');
    await page.waitForURL(/\/regions\/.*/);
    
    // Click on a region
    await page.click('text=Mountain Monasteries');
    
    // Should show travel cost
    await expect(page.locator('text=Travel Cost: 1 attention point')).toBeVisible();
  });
});

