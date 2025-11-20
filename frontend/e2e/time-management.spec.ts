import { test, expect } from '@playwright/test';

test.describe('Time Management', () => {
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

  test('should display attention points', async ({ page }) => {
    // Should see attention points in header
    await expect(page.locator('text=Attention Points')).toBeVisible();
    await expect(page.locator('text=/\\d+\\/\\d+/')).toBeVisible();
  });

  test('should navigate to time management screen', async ({ page }) => {
    // Click on Time Management
    await page.click('text=Time Management');
    
    // Should be on time management screen
    await expect(page).toHaveURL(/\/time\/.*/);
    await expect(page.locator('h1')).toContainText('Time Management');
  });

  test('should show current time allocation status', async ({ page }) => {
    await page.click('text=Time Management');
    await page.waitForURL(/\/time\/.*/);
    
    // Should show date, used points, remaining points
    await expect(page.locator('text=Date:')).toBeVisible();
    await expect(page.locator('text=Used:')).toBeVisible();
    await expect(page.locator('text=Remaining:')).toBeVisible();
  });

  test('should show activity costs', async ({ page }) => {
    await page.click('text=Time Management');
    await page.waitForURL(/\/time\/.*/);
    
    // Should show activity costs section
    await expect(page.locator('text=Activity Costs')).toBeVisible();
    await expect(page.locator('text=Dialogue')).toBeVisible();
    await expect(page.locator('text=Travel')).toBeVisible();
  });
});

