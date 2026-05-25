import { test, expect } from '@playwright/test';

test.describe('Provider Marketplace', () => {

  test('tab navigation - clicking Provider Marketplace shows marketplace page', async ({ page }) => {
    await page.goto('/');
    await page.getByRole('tab', { name: /Provider Marketplace/i }).click();
    await expect(page).toHaveURL(/marketplace/);
    await expect(page.getByRole('heading', { name: 'Provider Marketplace' })).toBeVisible();
  });

  test('registration form - fields are visible', async ({ page }) => {
    await page.goto('/marketplace');
    await expect(page.getByLabel('Company Name')).toBeVisible();
    await expect(page.getByLabel('Contact Email')).toBeVisible();
    await expect(page.getByLabel('Phone')).toBeVisible();
    await expect(page.getByLabel('Location')).toBeVisible();
    await expect(page.getByLabel('Truck Count')).toBeVisible();
    await expect(page.getByLabel(/Capacity/i)).toBeVisible();
  });

  test('registration form - validation prevents empty submission', async ({ page }) => {
    await page.goto('/marketplace');
    await page.getByRole('button', { name: 'Submit Registration' }).click();
    // HTML5 required validation fires — form should not show success snackbar
    await expect(page.getByText(/Candidate registered/i)).not.toBeVisible();
  });

  test('candidate list tab - table appears', async ({ page }) => {
    await page.goto('/marketplace');
    await page.getByRole('tab', { name: /Manage Candidates/i }).click();
    // Table header should be visible (even if no data yet)
    await expect(page.getByRole('columnheader', { name: 'Company' })).toBeVisible({ timeout: 10000 });
  });

  test('candidate list - status filter dropdown works', async ({ page }) => {
    await page.goto('/marketplace');
    await page.getByRole('tab', { name: /Manage Candidates/i }).click();
    // Open status filter
    await page.getByLabel('Status').click();
    await expect(page.getByRole('option', { name: 'Pending' })).toBeVisible();
    await expect(page.getByRole('option', { name: 'Approved' })).toBeVisible();
    await expect(page.getByRole('option', { name: 'Rejected' })).toBeVisible();
  });

  test('full registration flow - submit form and see candidate in list', async ({ page }) => {
    // This test requires the full docker-compose stack to be running
    const uniqueEmail = `e2e-test-${Date.now()}@fruits.com`;

    await page.goto('/marketplace');

    // Fill registration form
    await page.getByLabel('Company Name').fill('E2E Test Fruits Ltd');
    await page.getByLabel('Contact Email').fill(uniqueEmail);
    await page.getByLabel('Phone').fill('050-1234567');
    await page.getByLabel('Location').fill('Tel Aviv');
    await page.getByLabel('Truck Count').fill('3');
    await page.getByLabel(/Capacity/i).fill('50');

    // Add a product
    await page.getByLabel('Add Product').fill('apples');
    await page.getByRole('button', { name: 'Add' }).click();
    await expect(page.getByText('apples')).toBeVisible();

    // Submit
    await page.getByRole('button', { name: 'Submit Registration' }).click();

    // Expect success snackbar with candidate ID
    await expect(page.getByText(/Candidate registered/i)).toBeVisible({ timeout: 10000 });

    // Navigate to manage tab and verify candidate appears
    await page.getByRole('tab', { name: /Manage Candidates/i }).click();
    await expect(page.getByText('E2E Test Fruits Ltd')).toBeVisible({ timeout: 10000 });
  });

  test('approval flow - approve a pending candidate', async ({ page }) => {
    // This test requires a pending candidate to exist (run after registration test)
    await page.goto('/marketplace');
    await page.getByRole('tab', { name: /Manage Candidates/i }).click();

    // Wait for table to load
    await expect(page.getByRole('columnheader', { name: 'Company' })).toBeVisible({ timeout: 10000 });

    // If there's an Approve button visible, click it
    const approveButton = page.getByRole('button', { name: 'Approve' }).first();
    if (await approveButton.isVisible()) {
      await approveButton.click();
      // Expect success snackbar mentioning Provider ID
      await expect(page.getByText(/approved.*Provider ID/i)).toBeVisible({ timeout: 15000 });
    } else {
      // No pending candidates — that's OK for this run
      test.skip();
    }
  });

});
