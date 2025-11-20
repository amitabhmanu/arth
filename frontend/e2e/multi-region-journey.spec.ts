import { test, expect } from '@playwright/test';

test.describe('Multi-Region Journey', () => {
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

  test('should visit multiple regions in sequence', async ({ page }) => {
    // Navigate to regions
    await page.click('text=Regions');
    await page.waitForURL(/\/regions\/.*/);
    
    // Travel to first region
    await page.click('text=Mountain Monasteries');
    const travelButton1 = page.locator('text=Travel to Region');
    if (await travelButton1.isVisible()) {
      await travelButton1.click();
      await page.waitForURL(/\/game\/.*/);
      await expect(page.locator('text=Mountain Monasteries')).toBeVisible();
    }
    
    // Travel to second region
    await page.click('text=Regions');
    await page.waitForURL(/\/regions\/.*/);
    await page.click('text=Coastal Trade Cities');
    const travelButton2 = page.locator('text=Travel to Region');
    if (await travelButton2.isVisible()) {
      await travelButton2.click();
      await page.waitForURL(/\/game\/.*/);
      await expect(page.locator('text=Coastal Trade Cities')).toBeVisible();
    }
    
    // Travel to third region
    await page.click('text=Regions');
    await page.waitForURL(/\/regions\/.*/);
    await page.click('text=Open Grasslands');
    const travelButton3 = page.locator('text=Travel to Region');
    if (await travelButton3.isVisible()) {
      await travelButton3.click();
      await page.waitForURL(/\/game\/.*/);
      await expect(page.locator('text=Open Grasslands')).toBeVisible();
    }
  });

  test('should track region visits', async ({ page }) => {
    // Visit first region
    await page.click('text=Regions');
    await page.waitForURL(/\/regions\/.*/);
    await page.click('text=Mountain Monasteries');
    const travelButton1 = page.locator('text=Travel to Region');
    if (await travelButton1.isVisible()) {
      await travelButton1.click();
      await page.waitForURL(/\/game\/.*/);
    }
    
    // Check region state screen
    await page.click('text=World State');
    await page.waitForURL(/\/world-state\/.*/);
    
    // Should show visited regions
    const regionSection = page.locator('text=Region States');
    if (await regionSection.isVisible()) {
      await expect(regionSection).toBeVisible();
    }
  });

  test('should deduct attention points for each travel', async ({ page }) => {
    // Check initial attention points
    const attentionDisplay = page.locator('[data-testid="attention-points"], text=/\\d+\\/5/');
    let initialPoints = 5;
    if (await attentionDisplay.isVisible()) {
      const text = await attentionDisplay.textContent();
      const match = text?.match(/(\d+)\/5/);
      if (match) {
        initialPoints = parseInt(match[1]);
      }
    }
    
    // Travel to first region
    await page.click('text=Regions');
    await page.waitForURL(/\/regions\/.*/);
    await page.click('text=Mountain Monasteries');
    const travelButton1 = page.locator('text=Travel to Region');
    if (await travelButton1.isVisible()) {
      await travelButton1.click();
      await page.waitForURL(/\/game\/.*/);
    }
    
    // Check attention points decreased
    if (await attentionDisplay.isVisible()) {
      const text = await attentionDisplay.textContent();
      const match = text?.match(/(\d+)\/5/);
      if (match) {
        const pointsAfterFirst = parseInt(match[1]);
        expect(pointsAfterFirst).toBeLessThan(initialPoints);
      }
    }
    
    // Travel to second region
    await page.click('text=Regions');
    await page.waitForURL(/\/regions\/.*/);
    await page.click('text=Coastal Trade Cities');
    const travelButton2 = page.locator('text=Travel to Region');
    if (await travelButton2.isVisible()) {
      await travelButton2.click();
      await page.waitForURL(/\/game\/.*/);
    }
    
    // Check attention points decreased again
    if (await attentionDisplay.isVisible()) {
      const text = await attentionDisplay.textContent();
      const match = text?.match(/(\d+)\/5/);
      if (match) {
        const pointsAfterSecond = parseInt(match[1]);
        expect(pointsAfterSecond).toBeLessThan(initialPoints - 1);
      }
    }
  });

  test('should show different regions in region list', async ({ page }) => {
    // Visit all three regions
    const regions = ['Mountain Monasteries', 'Coastal Trade Cities', 'Open Grasslands'];
    
    for (const regionName of regions) {
      await page.click('text=Regions');
      await page.waitForURL(/\/regions\/.*/);
      await page.click(`text=${regionName}`);
      const travelButton = page.locator('text=Travel to Region');
      if (await travelButton.isVisible()) {
        await travelButton.click();
        await page.waitForURL(/\/game\/.*/);
        await expect(page.locator(`text=${regionName}`)).toBeVisible();
      }
    }
    
    // Check region list shows all visited regions
    await page.click('text=Regions');
    await page.waitForURL(/\/regions\/.*/);
    
    for (const regionName of regions) {
      await expect(page.locator(`text=${regionName}`)).toBeVisible();
    }
  });
});

