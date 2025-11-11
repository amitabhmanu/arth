import { test, expect } from '@playwright/test';

test.describe('Profile Tracking', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('http://localhost:5173/login');
    await page.fill('input[name="username"]', 'testuser');
    await page.fill('input[name="password"]', 'password123');
    await page.click('button[type="submit"]');
    await page.waitForURL('**/menu');
  });

  test('should update alignment scores from choices', async ({ page }) => {
    // Start game
    await page.click('text=Continue');
    await page.click('text=Select Mentor');
    await page.click('text=Marcus');
    
    // Make stoic choices
    for (let i = 0; i < 3; i++) {
      await page.click('button:has-text("I control")');
      await page.waitForTimeout(1000);
    }
    
    // Check profile
    await page.click('text=Profile');
    await expect(page.locator('text=/Stoicism/i')).toBeVisible();
    await expect(page.locator('text=/45|50|55/')).toBeVisible(); // Some score
  });

  test('should display dominant traditions', async ({ page }) => {
    // Make choices with different mentors
    await page.click('text=Continue');
    await page.click('text=Select Mentor');
    await page.click('text=Marcus');
    await page.click('button:has-text("I control")');
    
    await page.click('text=Switch Mentor');
    await page.click('text=Kenji');
    await page.click('button:has-text("I accept")');
    
    // Check profile
    await page.click('text=Profile');
    await expect(page.locator('text=/Dominant Traditions/i')).toBeVisible();
  });

  test('should track choice patterns', async ({ page }) => {
    // Make repeated choices
    await page.click('text=Continue');
    await page.click('text=Select Mentor');
    await page.click('text=Marcus');
    
    for (let i = 0; i < 3; i++) {
      await page.click('button:has-text("I focus on what I can control")');
      await page.waitForTimeout(1000);
    }
    
    // Check profile
    await page.click('text=Profile');
    await expect(page.locator('text=/Choice Patterns/i')).toBeVisible();
    await expect(page.locator('text=/focus_on_control/i')).toBeVisible();
  });
});

