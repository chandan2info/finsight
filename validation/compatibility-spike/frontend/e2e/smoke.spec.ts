import { test, expect } from '@playwright/test';

test('Angular production build loads in Chromium', async ({ page }) => {
  await page.goto('/');
  await expect(page.getByRole('heading', { name: 'FinSight compatibility spike' })).toBeVisible();
  await expect(page.locator('#status')).toContainText('Angular 22 and TypeScript 6');
});
