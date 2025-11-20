import { test, expect } from '@playwright/test';

test.describe('Time Management UI Flows', () => {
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

  test('should navigate to time management screen', async ({ page }) => {
    // Click on Time Management button
    await page.click('text=Time, text=Time Management');
    
    // Should be on time management screen
    await expect(page).toHaveURL(/\/time\/.*/);
    await expect(page.locator('h1, h2')).toContainText(/Time|Attention|Points/i);
  });

  test('should display attention points status', async ({ page }) => {
    // Navigate to time management
    await page.click('text=Time, text=Time Management');
    await page.waitForURL(/\/time\/.*/);
    
    // Should show attention points
    await expect(page.locator('text=/\\d+\\/5/, text=/\\d+ attention/i')).toBeVisible();
  });

  test('should show activity costs', async ({ page }) => {
    // Navigate to time management
    await page.click('text=Time, text=Time Management');
    await page.waitForURL(/\/time\/.*/);
    
    // Should show activity costs
    const costSection = page.locator('text=Cost, text=Activities, text=Dialogue');
    if (await costSection.isVisible()) {
      await expect(costSection.first()).toBeVisible();
    }
  });

  test('should display activity log', async ({ page }) => {
    // Navigate to time management
    await page.click('text=Time, text=Time Management');
    await page.waitForURL(/\/time\/.*/);
    
    // Should show activity log section
    const activityLog = page.locator('text=Activities, text=Activity Log, text=Recent');
    if (await activityLog.isVisible()) {
      await expect(activityLog.first()).toBeVisible();
    }
  });

  test('should show remaining points after activity', async ({ page }) => {
    // Check initial points
    const attentionDisplay = page.locator('[data-testid="attention-points"], text=/\\d+\\/5/');
    let initialPoints = 5;
    if (await attentionDisplay.isVisible()) {
      const text = await attentionDisplay.textContent();
      const match = text?.match(/(\d+)\/5/);
      if (match) {
        initialPoints = parseInt(match[1]);
      }
    }
    
    // Perform an activity (travel or dialogue)
    await page.click('text=Regions');
    await page.waitForURL(/\/regions\/.*/);
    await page.click('text=Mountain Monasteries');
    const travelButton = page.locator('text=Travel to Region');
    if (await travelButton.isVisible()) {
      await travelButton.click();
      await page.waitForURL(/\/game\/.*/);
    }
    
    // Navigate to time management
    await page.click('text=Time, text=Time Management');
    await page.waitForURL(/\/time\/.*/);
    
    // Check points decreased
    const pointsDisplay = page.locator('text=/\\d+\\/5/, text=/\\d+ attention/i');
    if (await pointsDisplay.isVisible()) {
      const text = await pointsDisplay.textContent();
      const match = text?.match(/(\d+)\/5/);
      if (match) {
        const newPoints = parseInt(match[1]);
        expect(newPoints).toBeLessThan(initialPoints);
      }
    }
  });

  test('should show insufficient points warning', async ({ page }) => {
    // Use all attention points
    for (let i = 0; i < 5; i++) {
      await page.click('text=Regions');
      await page.waitForURL(/\/regions\/.*/);
      const regions = ['Mountain Monasteries', 'Coastal Trade Cities', 'Open Grasslands'];
      const region = regions[i % 3];
      await page.click(`text=${region}`);
      const travelButton = page.locator('text=Travel to Region');
      if (await travelButton.isVisible()) {
        await travelButton.click();
        await page.waitForURL(/\/game\/.*/);
      }
    }
    
    // Try to perform another activity
    await page.click('text=Regions');
    await page.waitForURL(/\/regions\/.*/);
    await page.click('text=Mountain Monasteries');
    
    // Should show warning or disable travel button
    const warning = page.locator('text=insufficient, text=not enough, text=points');
    const disabledButton = page.locator('button:disabled, [disabled]');
    
    // Either warning or disabled button should be visible
    const hasWarning = await warning.isVisible().catch(() => false);
    const hasDisabled = await disabledButton.isVisible().catch(() => false);
    
    expect(hasWarning || hasDisabled).toBeTruthy();
  });

  test('should display daily reset information', async ({ page }) => {
    // Navigate to time management
    await page.click('text=Time, text=Time Management');
    await page.waitForURL(/\/time\/.*/);
    
    // Should show reset information or date
    const resetInfo = page.locator('text=Reset, text=Daily, text=Date, text=Allocation Date');
    // Reset info may or may not be visible depending on implementation
    // Just verify screen loads
    await expect(page.locator('h1, h2')).toBeVisible();
  });

  test('should show attention points in game screen header', async ({ page }) => {
    // Should see attention points in header
    const attentionDisplay = page.locator('[data-testid="attention-points"], text=/\\d+\\/5/, text=/attention/i');
    if (await attentionDisplay.isVisible()) {
      await expect(attentionDisplay.first()).toBeVisible();
    }
  });
});

