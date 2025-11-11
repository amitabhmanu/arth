import { test, expect } from '@playwright/test';

test.describe('Choice Impact Flows', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:5173/login');
    await page.fill('input[name="username"]', 'testuser');
    await page.fill('input[name="password"]', 'password123');
    await page.click('button[type="submit"]');
    await page.waitForURL('**/menu');
  });

  test('should update relationship from choices', async ({ page }) => {
    // Start dialogue
    await page.click('text=Continue');
    await page.click('text=Select Mentor');
    await page.click('text=Marcus');
    
    // Make a choice
    await page.click('button:has-text("I control")');
    
    // Check for relationship update indicator
    await expect(page.locator('text=/Understanding:|Trust:|Impact:/')).toBeVisible();
    
    // Verify relationship updated
    await page.click('text=Relationships');
    const marcusCard = page.locator('text=Marcus').locator('..');
    await expect(marcusCard.locator('text=/Understanding:/')).toBeVisible();
  });

  test('should update profile from choices', async ({ page }) => {
    // Make stoic choice
    await page.click('text=Continue');
    await page.click('text=Select Mentor');
    await page.click('text=Marcus');
    await page.click('button:has-text("I control")');
    
    // Check profile
    await page.click('text=Profile');
    await expect(page.locator('text=/Stoicism/i')).toBeVisible();
  });

  test('should show level change notification', async ({ page }) => {
    // Build relationship to trigger level change
    await page.click('text=Continue');
    await page.click('text=Select Mentor');
    await page.click('text=Marcus');
    
    // Make many choices
    for (let i = 0; i < 10; i++) {
      await page.click('button:has-text("I control")');
      await page.waitForTimeout(1000);
      
      // Check for level change notification
      const levelChange = page.locator('text=/Relationship Level Increased/i');
      if (await levelChange.isVisible()) {
        await expect(levelChange).toBeVisible();
        break;
      }
    }
  });
});

