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

// Repeat-run isolation (correction 4): every run creates its own lead with a unique run marker
// and reads only that lead. It never resets, truncates or deletes other rows in the database.
test("a salesperson reads their own lead history by keyboard at 375 px", async ({ page }) => {
  const runMarker = `${Date.now()}-${Math.floor(Math.random() * 100000)}`;
  const leadName = `E2E History ${runMarker}`;

  await signIn(page, managerEmail, managerPassword);
  await page.goto("/leads/new/");
  await page.getByLabel("Lead name").focus();
  await page.keyboard.type(leadName);
  await page.keyboard.press("Tab");
  await expect(page.getByLabel("Owner")).toBeFocused();
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("Tab");
  await expect(page.getByTestId("create-lead-submit")).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.getByRole("heading", { name: leadName })).toBeVisible();

  const leadPath = new URL(page.url()).pathname;
  await page.getByTestId("sign-out").click();
  await expect(page).toHaveURL("/login/");

  await signIn(page, "salesperson1@example.test", salespersonPassword);
  await page.goto(leadPath);
  await expect(page.getByRole("heading", { name: leadName })).toBeVisible();

  // Keyboard only: focus the history link on the lead page and press Enter.
  await page.getByTestId("lead-history-link").focus();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(new RegExp(`${leadPath}history/$`));

  const entries = page.getByTestId("history-entry");
  await expect(entries).toHaveCount(1);
  await expect(entries.first().getByTestId("history-event-type")).toHaveText("CREATED");
  await expect(entries.first().getByTestId("history-time")).toContainText("Dhaka time");

  const scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(scrollWidth).toBeLessThanOrEqual(375);
});
