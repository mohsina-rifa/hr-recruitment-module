import { expect, test } from "@playwright/test";

const managerEmail = process.env.SEED_MANAGER_EMAIL ?? "manager@example.test";
const managerPassword = process.env.SEED_MANAGER_PASSWORD ?? "";
const salespersonPassword = process.env.SEED_SALESPERSON_PASSWORD ?? "";

async function signIn(page, email, password) {
  await page.goto("/login/");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL("/");
}

// Read-only: this run creates no data and never resets or truncates the development database,
// so a second run on the same database passes the same way (correction 4).
test("the manager reads the team page by keyboard with the counts at 375 px", async ({ page }) => {
  await signIn(page, managerEmail, managerPassword);

  // Keyboard only: focus the header link and press Enter.
  await page.getByTestId("nav-team").focus();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL("/team/");

  await expect(page.getByRole("heading", { name: "Team" })).toBeVisible();
  await expect(page.getByTestId("team-week-window")).toContainText("(Dhaka time)");

  const rows = page.getByTestId("team-row");
  const empty = page.getByTestId("team-empty");
  expect((await rows.count()) > 0 || (await empty.count()) > 0).toBe(true);
  if ((await rows.count()) > 0) {
    await expect(rows.first().getByTestId("team-overdue")).toBeVisible();
    await expect(rows.first().getByTestId("team-done-this-week")).toBeVisible();
  }

  const scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(scrollWidth).toBeLessThanOrEqual(375);
});

test("a salesperson gets 403 on the team page and has no team link (AC5.1.3)", async ({ page }) => {
  await signIn(page, "salesperson1@example.test", salespersonPassword);
  await expect(page.getByTestId("nav-team")).toHaveCount(0);
  const response = await page.goto("/team/");
  expect(response.status()).toBe(403);
});
