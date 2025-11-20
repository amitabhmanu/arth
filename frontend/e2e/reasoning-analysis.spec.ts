import { test, expect } from '@playwright/test';

test.describe('Reasoning Analysis Flow', () => {
  test.beforeEach(async ({ page }) => {
    await page.goto('/');
    // Add login logic here if needed
  });

  test('should input free-text reasoning', async ({ page }) => {
    // Start dialogue
    await page.click('text=Start Dialogue');
    await page.selectOption('select[name="mentor"]', 'kenji');
    await page.click('button:has-text("Start")');
    
    // Select free-text reasoning option
    await page.click('button:has-text("Free Text Reasoning")');
    
    // Enter reasoning
    await page.fill('textarea[placeholder*="Explain your reasoning"]', 
      'I believe that helping others without attachment aligns with Buddhist principles of compassion.');
    
    // Submit reasoning
    await page.click('button:has-text("Submit")');
    
    // Verify reasoning analysis is displayed
    await expect(page.locator('.reasoning-analysis')).toBeVisible();
  });

  test('should display philosophical frameworks detected', async ({ page }) => {
    // Enter reasoning with specific keywords
    await page.fill('textarea[placeholder*="Explain your reasoning"]',
      'I value virtue and duty in my actions, following stoic principles.');
    
    await page.click('button:has-text("Submit")');
    
    // Verify frameworks are detected
    await expect(page.locator('.framework-indicator')).toContainText('stoicism');
  });

  test('should show reasoning quality metrics', async ({ page }) => {
    await page.fill('textarea[placeholder*="Explain your reasoning"]',
      'This is a well-thought-out response that demonstrates deep understanding.');
    
    await page.click('button:has-text("Submit")');
    
    // Verify quality metrics displayed
    await expect(page.locator('.reasoning-quality')).toBeVisible();
    await expect(page.locator('.reasoning-quality')).toContainText('clarity');
    await expect(page.locator('.reasoning-quality')).toContainText('depth');
  });

  test('should display contradictions if detected', async ({ page }) => {
    // Enter reasoning with contradictions
    await page.fill('textarea[placeholder*="Explain your reasoning"]',
      'I value both individual freedom and strict community rules.');
    
    await page.click('button:has-text("Submit")');
    
    // Verify contradictions are highlighted
    await expect(page.locator('.contradiction-warning')).toBeVisible();
  });
});

