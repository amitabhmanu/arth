import { test, expect } from '@playwright/test';

test.describe('Reflection Prompt Flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
    // Add login logic here if needed
  });

  test('should display reflection prompt', async ({ page }) => {
    // Start a dialogue that triggers a reflection prompt
    await page.click('text=Start Dialogue');
    await page.selectOption('select[name="mentor"]', 'marcus');
    await page.click('button:has-text("Start")');
    
    // Make choices that trigger reflection
    await page.click('button:has-text("Continue")');
    
    // Verify reflection prompt appears
    await expect(page.locator('.reflection-prompt')).toBeVisible();
    await expect(page.locator('.reflection-prompt')).toContainText('reflect');
  });

  test('should answer reflection prompt', async ({ page }) => {
    // Wait for reflection prompt to appear
    await page.waitForSelector('.reflection-prompt');
    
    // Fill in response
    await page.fill('textarea[placeholder*="Your response"]', 'I learned that virtue is important in decision-making.');
    
    // Submit response
    await page.click('button:has-text("Submit")');
    
    // Verify prompt is marked as answered
    await expect(page.locator('.reflection-prompt')).toHaveClass(/answered/);
  });

  test('should view reflection prompts list', async ({ page }) => {
    // Navigate to journal screen
    await page.click('text=Journal');
    
    // Click reflection prompts tab
    await page.click('button:has-text("Reflection Prompts")');
    
    // Verify prompts are listed
    await expect(page.locator('.reflection-prompt-item')).toBeVisible();
  });

  test('should filter answered and unanswered prompts', async ({ page }) => {
    await page.click('text=Journal');
    await page.click('button:has-text("Reflection Prompts")');
    
    // Filter by unanswered
    await page.click('button:has-text("Unanswered")');
    
    // Verify only unanswered prompts shown
    const prompts = page.locator('.reflection-prompt-item');
    const count = await prompts.count();
    for (let i = 0; i < count; i++) {
      await expect(prompts.nth(i)).not.toHaveClass(/answered/);
    }
  });
});

