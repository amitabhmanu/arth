import { test, expect } from '@playwright/test';

test.describe('Synthesis Crisis Flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
    // Add login logic here if needed
  });

  test('should trigger synthesis crisis when conditions met', async ({ page }) => {
    // Build relationships with multiple mentors to level 3+
    // This would require multiple dialogue exchanges
    // For now, we'll simulate the crisis trigger
    
    // Navigate to synthesis screen or wait for crisis modal
    await page.waitForSelector('.synthesis-crisis-modal', { timeout: 30000 });
    
    // Verify crisis is displayed
    await expect(page.locator('.synthesis-crisis-modal')).toBeVisible();
    await expect(page.locator('.synthesis-crisis-modal')).toContainText('conflicting');
  });

  test('should display conflicting philosophies', async ({ page }) => {
    await page.waitForSelector('.synthesis-crisis-modal');
    
    // Verify conflicting philosophies are shown
    await expect(page.locator('.conflicting-philosophy')).toHaveCount(2);
    await expect(page.locator('.conflicting-philosophy')).toContainText('stoicism');
    await expect(page.locator('.conflicting-philosophy')).toContainText('buddhism');
  });

  test('should resolve synthesis crisis', async ({ page }) => {
    await page.waitForSelector('.synthesis-crisis-modal');
    
    // Fill in resolution
    await page.fill('textarea[placeholder*="Your resolution"]',
      'I will help the village while also honoring my commitment by sending a message to the mentor explaining the situation.');
    
    await page.fill('textarea[placeholder*="Your reasoning"]',
      'This approach integrates both philosophies: helping others (Buddhism) while maintaining commitments (Stoicism).');
    
    // Select synthesis approach
    await page.selectOption('select[name="synthesisApproach"]', 'integrative');
    
    // Submit resolution
    await page.click('button:has-text("Resolve")');
    
    // Verify synthesis score is displayed
    await expect(page.locator('.synthesis-score')).toBeVisible();
    
    // Verify crisis is resolved
    await expect(page.locator('.synthesis-crisis-modal')).not.toBeVisible();
  });

  test('should view active crises', async ({ page }) => {
    // Navigate to synthesis screen
    await page.click('text=Synthesis');
    
    // Verify active crises are listed
    await expect(page.locator('.crisis-item')).toBeVisible();
  });

  test('should view resolved crises', async ({ page }) => {
    await page.click('text=Synthesis');
    
    // Switch to resolved tab
    await page.click('button:has-text("Resolved")');
    
    // Verify resolved crises are shown
    await expect(page.locator('.crisis-item.resolved')).toBeVisible();
  });
});

