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

// A far-future day (random within ~8 years) so repeat runs on one day never share a slot.
function freshSlot() {
  const offsetDays = 400 + Math.floor(Math.random() * 3000);
  const day = new Date(Date.now() + offsetDays * 24 * 60 * 60 * 1000);
  const date = day.toISOString().slice(0, 10);
  const minute = String(Math.floor(Math.random() * 60)).padStart(2, "0");
  return { date, time: `09:${minute}` };
}

test("the salesperson reaches the worklist by keyboard and sees the three groups in order at 375 px", async ({
  page,
}) => {
  await signIn(page, "salesperson1@example.test", salespersonPassword);

  // Keyboard only: focus the header link and press Enter.
  await page.getByTestId("nav-worklist").focus();
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL("/worklist/");

  const overdue = page.getByTestId("worklist-overdue");
  const today = page.getByTestId("worklist-today");
  const upcoming = page.getByTestId("worklist-upcoming");
  await expect(overdue).toBeVisible();
  await expect(today).toBeVisible();
  await expect(upcoming).toBeVisible();

  // Each group shows its rows or the plain text message, never a blank section.
  for (const group of [overdue, today, upcoming]) {
    const rows = group.getByTestId("worklist-row");
    const empty = group.getByTestId(/worklist-.*-empty/);
    expect((await rows.count()) > 0 || (await empty.count()) > 0).toBe(true);
  }
});

test("the salesperson plans a follow-up, finds it in Upcoming and marks it Done by keyboard", async ({
  page,
}) => {
  const slot = freshSlot();
  const note = `Worklist check ${Date.now()}`;
  // Repeat-run isolation (correction 4): a fresh lead per run, so earlier runs' rows never push this one off the page.
  const runMarker = `${Date.now()}-${Math.floor(Math.random() * 100000)}`;
  const leadName = `E2E Worklist ${runMarker}`;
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

  const plan = page.getByTestId("follow-up-plan-form");
  await plan.getByTestId("follow-up-date").fill(slot.date);
  await plan.getByTestId("follow-up-time").fill(slot.time);
  await page.getByTestId("follow-up-note").fill(note);
  await page.getByTestId("follow-up-plan-submit").focus();
  await page.keyboard.press("Enter");
  await expect(page.getByTestId("follow-up-row").filter({ hasText: note }).first()).toBeVisible();

  await page.goto("/worklist/");
  const row = page.getByTestId("worklist-upcoming").getByTestId("worklist-row").filter({
    hasText: note,
  });
  await expect(row).toBeVisible();

  // Keyboard only: type the outcome, then move to Mark Done and press Enter.
  await row.getByTestId("follow-up-outcome").fill("Agreed a sample");
  await row.getByTestId("follow-up-done").focus();
  await page.keyboard.press("Enter");
  await expect(
    page.getByTestId("worklist-upcoming").getByTestId("worklist-row").filter({ hasText: note }),
  ).toHaveCount(0);
});
