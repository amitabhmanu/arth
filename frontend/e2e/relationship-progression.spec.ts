import { test, expect } from '@playwright/test';

test.describe('Relationship Progression', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:5173/login');
    await page.fill('input[name="username"]', 'testuser');
    await page.fill('input[name="password"]', 'password123');
    await page.click('button[type="submit"]');
    await page.waitForURL('**/menu');
  });

  test('should progress relationship level through dialogue', async ({ page }) => {
    // Start game
    await page.click('text=Continue');
    await page.click('text=Select Mentor');
    await page.click('text=Marcus');
    
    // Make multiple choices to build relationship
    for (let i = 0; i < 5; i++) {
      await page.click('button:has-text("I control")');
      await page.waitForTimeout(1000); // Wait for response
    }
    
    // Check relationship level
    await page.click('text=Relationships');
    await expect(page.locator('text=/Student|Friend|Confidant/')).toBeVisible();
  });

  test('should show progression history', async ({ page }) => {
    // Build relationship
    await page.click('text=Continue');
    await page.click('text=Select Mentor');
    await page.click('text=Marcus');
    
    // Make choices to progress
    for (let i = 0; i < 3; i++) {
      await page.click('button:has-text("I control")');
      await page.waitForTimeout(1000);
    }
    
    // Check progression history
    await page.click('text=Relationships');
    await page.click('text=View Full Details');
    
    // Should show progression history
    await expect(page.locator('text=/Progression History/i')).toBeVisible();
  });

  test('should display relationship update indicators', async ({ page }) => {
    // Start dialogue
    await page.click('text=Continue');
    await page.click('text=Select Mentor');
    await page.click('text=Marcus');
    
    // Make a choice
    await page.click('button:has-text("I control")');
    
    // Should show update indicator
    await expect(page.locator('text=/Understanding:|Trust:|Impact:/')).toBeVisible();
  });
});

