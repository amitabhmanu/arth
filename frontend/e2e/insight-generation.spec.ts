import { test, expect } from '@playwright/test';

test.describe('Insight Generation Flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
    // Add login logic here if needed
  });

  test('should view generated insights', async ({ page }) => {
    // Navigate to insights screen
    await page.click('text=Insights');
    
    // Verify insights are displayed
    await expect(page.locator('.insight-card')).toBeVisible();
  });

  test('should filter insights by type', async ({ page }) => {
    await page.click('text=Insights');
    
    // Click pattern filter
    await page.click('button:has-text("Pattern")');
    
    // Verify only pattern insights shown
    const insights = page.locator('.insight-card');
    const count = await insights.count();
    for (let i = 0; i < count; i++) {
      await expect(insights.nth(i)).toContainText('pattern');
    }
  });

  test('should mark insight as viewed', async ({ page }) => {
    await page.click('text=Insights');
    
    // Click on an unviewed insight
    const unviewedInsight = page.locator('.insight-card:has(.unviewed-badge)').first();
    await unviewedInsight.click();
    
    // Verify badge is removed
    await expect(unviewedInsight.locator('.unviewed-badge')).not.toBeVisible();
  });

  test('should display pattern visualization', async ({ page }) => {
    await page.click('text=Insights');
    
    // Navigate to patterns tab
    await page.click('button:has-text("Patterns")');
    
    // Verify chart is displayed
    await expect(page.locator('.pattern-chart')).toBeVisible();
  });

  test('should generate new insights', async ({ page }) => {
    await page.click('text=Insights');
    
    // Click generate button
    await page.click('button:has-text("Generate Insights")');
    
    // Wait for generation to complete
    await page.waitForSelector('.insight-card', { timeout: 10000 });
    
    // Verify new insights appear
    const insights = page.locator('.insight-card');
    await expect(insights.count()).toBeGreaterThan(0);
  });
});

