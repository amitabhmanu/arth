import { test, expect } from '@playwright/test';

test.describe('Journal Entry Flow', () => {
  test.beforeEach(async ({ page }) => {
    // Navigate to app and login
    await page.goto('/');
    // Add login logic here if needed
  });

  test('should create a new journal entry', async ({ page }) => {
    // Navigate to journal screen
    await page.click('text=Journal');
    
    // Click new entry button
    await page.click('button:has-text("New Entry")');
    
    // Fill in entry form
    await page.fill('input[placeholder*="Title"]', 'My First Reflection');
    await page.fill('textarea[placeholder*="Content"]', 'Today I learned about stoicism and its principles.');
    
    // Select category
    await page.selectOption('select[name="category"]', 'reflection');
    
    // Add tags
    await page.fill('input[placeholder*="Add tag"]', 'stoicism');
    await page.press('input[placeholder*="Add tag"]', 'Enter');
    
    // Save entry
    await page.click('button:has-text("Save")');
    
    // Verify entry appears in list
    await expect(page.locator('text=My First Reflection')).toBeVisible();
  });

  test('should search journal entries', async ({ page }) => {
    await page.click('text=Journal');
    
    // Use search input
    await page.fill('input[placeholder*="Search"]', 'stoicism');
    
    // Verify filtered results
    await expect(page.locator('.journal-entry')).toContainText('stoicism');
  });

  test('should filter entries by category', async ({ page }) => {
    await page.click('text=Journal');
    
    // Click category filter
    await page.click('button:has-text("Reflection")');
    
    // Verify only reflection entries shown
    const entries = page.locator('.journal-entry');
    const count = await entries.count();
    for (let i = 0; i < count; i++) {
      await expect(entries.nth(i)).toContainText('reflection');
    }
  });

  test('should edit an existing entry', async ({ page }) => {
    await page.click('text=Journal');
    
    // Click on an entry
    await page.click('.journal-entry:first-child');
    
    // Click edit button
    await page.click('button:has-text("Edit")');
    
    // Modify content
    await page.fill('textarea', 'Updated content');
    
    // Save changes
    await page.click('button:has-text("Save")');
    
    // Verify update
    await expect(page.locator('text=Updated content')).toBeVisible();
  });

  test('should delete an entry', async ({ page }) => {
    await page.click('text=Journal');
    
    // Click on an entry
    await page.click('.journal-entry:first-child');
    
    // Click delete button
    await page.click('button:has-text("Delete")');
    
    // Confirm deletion
    await page.click('button:has-text("Confirm")');
    
    // Verify entry is removed
    await expect(page.locator('.journal-entry:first-child')).not.toBeVisible();
  });
});

