import { test, expect } from '@playwright/test';

test.describe('Mentor Switching', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:5173/login');
    await page.fill('input[name="username"]', 'testuser');
    await page.fill('input[name="password"]', 'password123');
    await page.click('button[type="submit"]');
    await page.waitForURL('**/menu');
  });

  test('should switch between mentors', async ({ page }) => {
    // Start with Marcus
    await page.click('text=Continue');
    await page.click('text=Select Mentor');
    await page.click('text=Marcus');
    
    await expect(page.locator('text=Marcus')).toBeVisible();
    
    // Switch to Kenji
    await page.click('text=Switch Mentor');
    await page.click('text=Kenji');
    
    await expect(page.locator('text=Kenji')).toBeVisible();
    
    // Switch back to Marcus
    await page.click('text=Switch Mentor');
    await page.click('text=Marcus');
    
    await expect(page.locator('text=Marcus')).toBeVisible();
  });

  test('should preserve dialogue state when switching', async ({ page }) => {
    // Start dialogue with Marcus
    await page.click('text=Continue');
    await page.click('text=Select Mentor');
    await page.click('text=Marcus');
    
    // Make a choice
    await page.click('button:has-text("I\'m searching")');
    
    // Switch to Kenji
    await page.click('text=Switch Mentor');
    await page.click('text=Kenji');
    
    // Switch back to Marcus
    await page.click('text=Switch Mentor');
    await page.click('text=Marcus');
    
    // Dialogue should continue
    await expect(page.locator('text=/I see|Tell me/')).toBeVisible();
  });
});

