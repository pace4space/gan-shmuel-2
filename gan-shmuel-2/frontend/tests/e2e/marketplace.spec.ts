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
    // Wait for table to load first
    await expect(page.getByRole('columnheader', { name: 'Company' })).toBeVisible({ timeout: 10000 });
    // Open status filter via its aria-labelledby id
    await page.locator('#status-filter-select').click();
    await expect(page.getByRole('option', { name: 'Pending' })).toBeVisible();
    await expect(page.getByRole('option', { name: 'Approved' })).toBeVisible();
    await expect(page.getByRole('option', { name: 'Rejected' })).toBeVisible();
    // Close dropdown by pressing Escape
    await page.keyboard.press('Escape');
  });

  test('full registration flow - submit form and see candidate in list', async ({ page }) => {
    const ts = Date.now();
    const uniqueEmail = `e2e-${ts}@fruits.com`;
    const uniqueCompany = `E2E Fruits ${ts}`;

    await page.goto('/marketplace');

    // Fill registration form
    await page.getByLabel('Company Name').fill(uniqueCompany);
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
    await expect(page.getByRole('cell', { name: uniqueCompany }).first()).toBeVisible({ timeout: 10000 });
  });

  test('approval flow - register then approve a candidate', async ({ page }) => {
    const ts = Date.now();
    const uniqueEmail = `e2e-approve-${ts}@fruits.com`;
    const uniqueCompany = `E2E Approve ${ts}`;

    await page.goto('/marketplace');

    // Step 1: Register a fresh candidate
    await page.getByLabel('Company Name').fill(uniqueCompany);
    await page.getByLabel('Contact Email').fill(uniqueEmail);
    await page.getByLabel('Phone').fill('050-9876543');
    await page.getByLabel('Location').fill('Haifa');
    await page.getByLabel('Truck Count').fill('2');
    await page.getByLabel(/Capacity/i).fill('20');
    await page.getByLabel('Add Product').fill('oranges');
    await page.getByRole('button', { name: 'Add' }).click();
    await page.getByRole('button', { name: 'Submit Registration' }).click();
    await expect(page.getByText(/Candidate registered/i)).toBeVisible({ timeout: 10000 });

    // Step 2: Switch to manage tab and find the new candidate
    await page.getByRole('tab', { name: /Manage Candidates/i }).click();
    await expect(page.getByRole('cell', { name: uniqueCompany }).first()).toBeVisible({ timeout: 10000 });

    // Step 3: Approve it — find the Approve button in the same row
    const row = page.getByRole('row').filter({ hasText: uniqueCompany });
    await row.getByRole('button', { name: 'Approve' }).click();

    // Step 4: Expect success snackbar with provider ID
    await expect(page.getByText(/Provider ID/i)).toBeVisible({ timeout: 15000 });

    // Step 5: The status chip in the row should now show "approved"
    await expect(row.getByText('approved')).toBeVisible({ timeout: 10000 });
  });

});
