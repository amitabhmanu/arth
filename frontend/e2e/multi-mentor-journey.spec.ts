import { test, expect } from '@playwright/test';

test.describe('Multi-Mentor Journey', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to login page
    await page.goto('http://localhost:5173/login');
    
    // Login (assuming test user exists)
    await page.fill('input[name="username"]', 'testuser');
    await page.fill('input[name="password"]', 'password123');
    await page.click('button[type="submit"]');
    
    // Wait for navigation to menu
    await page.waitForURL('**/menu');
  });

  test('should allow meeting multiple mentors', async ({ page }) => {
    // Create or select a session
    const newJourneyButton = page.getByRole('button', { name: /new journey/i });
    if (await newJourneyButton.isVisible()) {
      await newJourneyButton.click();
    } else {
      // Select existing session
      await page.click('text=Continue');
    }
    
    // Navigate to mentor selection
    await page.click('text=Select Mentor');
    await page.waitForURL('**/mentors/**');
    
    // Select Marcus
    await page.click('text=Marcus');
    await page.waitForURL('**/game/**');
    
    // Start dialogue with Marcus
    await expect(page.locator('text=I see you carry')).toBeVisible();
    
    // Navigate back to mentor selection
    await page.click('text=Switch Mentor');
    await page.waitForURL('**/mentors/**');
    
    // Select Kenji
    await page.click('text=Kenji');
    await page.waitForURL('**/game/**');
    
    // Start dialogue with Kenji
    await expect(page.locator('text=The path finds')).toBeVisible();
    
    // Verify both relationships exist
    await page.click('text=Relationships');
    await page.waitForURL('**/relationships/**');
    
    await expect(page.locator('text=Marcus')).toBeVisible();
    await expect(page.locator('text=Kenji')).toBeVisible();
  });

  test('should track relationships independently', async ({ page }) => {
    // Navigate to game
    await page.click('text=Continue');
    await page.click('text=Select Mentor');
    await page.click('text=Marcus');
    
    // Make a choice with Marcus
    await page.click('button:has-text("I\'m searching for meaning")');
    
    // Check relationship with Marcus
    await page.click('text=Relationships');
    const marcusCard = page.locator('text=Marcus').locator('..');
    await expect(marcusCard.locator('text=/Understanding:/')).toBeVisible();
    
    // Switch to Kenji
    await page.click('text=Switch Mentor');
    await page.click('text=Kenji');
    
    // Make a choice with Kenji
    await page.click('button:has-text("I accept")');
    
    // Check both relationships
    await page.click('text=Relationships');
    await expect(page.locator('text=Marcus')).toBeVisible();
    await expect(page.locator('text=Kenji')).toBeVisible();
  });

  test('should display relationship levels correctly', async ({ page }) => {
    // Navigate to relationships screen
    await page.click('text=Continue');
    await page.click('text=Relationships');
    
    // Check that relationship levels are displayed
    await expect(page.locator('text=/Acquaintance|Student|Friend|Confidant/')).toBeVisible();
  });
});

