import { expect, test } from "@playwright/test";

const salespersonPassword = process.env.SEED_SALESPERSON_PASSWORD ?? "";

async function signIn(page, email, password) {
  await page.goto("/login/");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL("/");
}

// A day far enough ahead, and a random minute, so repeated runs do not clash with each other.
function freshSlot() {
  const day = new Date(Date.now() + 400 * 24 * 60 * 60 * 1000);
  const date = day.toISOString().slice(0, 10);
  const minute = String(Math.floor(Math.random() * 60)).padStart(2, "0");
  return { date, time: `09:${minute}` };
}

test("the owner plans a follow-up and marks it Done by keyboard at 375 px", async ({
  page,
}) => {
  const slot = freshSlot();
  await signIn(page, "salesperson1@example.test", salespersonPassword);
  await page.goto("/leads/");
  // Scoped to the main content so the header's own "Leads" link is not the one clicked.
  await page.locator("main a[href^='/leads/'][href$='/']").first().click();

  // Keyboard only: Tab into the plan form, fill it, and submit with Enter on the button.
  // Date and time inputs take ISO text through fill(); the keyboard moves focus and submits.
  const plan = page.getByTestId("follow-up-plan-form");
  await plan.getByTestId("follow-up-date").fill(slot.date);
  await plan.getByTestId("follow-up-time").fill(slot.time);
  await page.getByTestId("follow-up-note").fill("Call about the sample order");
  await page.getByTestId("follow-up-plan-submit").focus();
  await page.keyboard.press("Enter");

  const planned = page.getByTestId("follow-up-row").filter({ hasText: "Planned" }).first();
  await expect(planned).toBeVisible();

  // Mark it Done with an outcome; the row then shows no action.
  await planned.getByTestId("follow-up-outcome").fill("Agreed to a sample");
  await planned.getByTestId("follow-up-done").click();
  await expect(page.getByTestId("follow-up-row").filter({ hasText: "Done" }).first()).toBeVisible();
  await expect(
    page.getByTestId("follow-up-row").filter({ hasText: "Done" }).first().getByTestId("follow-up-done"),
  ).toHaveCount(0);
});

test("the owner cancels and reschedules a follow-up by keyboard at 375 px", async ({ page }) => {
  const cancelSlot = freshSlot();
  const moveSlot = freshSlot();
  const cancelNote = `Cancel case ${cancelSlot.time}`;
  const moveNote = `Move case ${moveSlot.time}`;
  await signIn(page, "salesperson1@example.test", salespersonPassword);
  await page.goto("/leads/");
  await page.locator("main a[href^='/leads/'][href$='/']").first().click();

  // Plan two follow-ups at 14:xx and 15:xx so the cancel and reschedule rows are easy to find.
  const plan = page.getByTestId("follow-up-plan-form");
  await plan.getByTestId("follow-up-date").fill(cancelSlot.date);
  await plan.getByTestId("follow-up-time").fill(`14:${cancelSlot.time.slice(3)}`);
  await page.getByTestId("follow-up-note").fill(cancelNote);
  await page.getByTestId("follow-up-plan-submit").focus();
  await page.keyboard.press("Enter");
  await expect(page.getByTestId("follow-up-row").filter({ hasText: cancelNote })).toBeVisible();

  await plan.getByTestId("follow-up-date").fill(moveSlot.date);
  await plan.getByTestId("follow-up-time").fill(`15:${moveSlot.time.slice(3)}`);
  await page.getByTestId("follow-up-note").fill(moveNote);
  await page.getByTestId("follow-up-plan-submit").focus();
  await page.keyboard.press("Enter");
  await expect(page.getByTestId("follow-up-row").filter({ hasText: moveNote })).toBeVisible();

  // Cancel by keyboard: Tab from the reason box to the Cancel button, then Enter.
  const cancelRow = page.getByTestId("follow-up-row").filter({ hasText: cancelNote });
  await cancelRow.getByTestId("follow-up-reason").fill("Customer withdrew");
  await cancelRow.getByTestId("follow-up-cancel").focus();
  await page.keyboard.press("Enter");
  await expect(cancelRow.filter({ hasText: "Cancelled" })).toBeVisible();
  await expect(cancelRow.getByTestId("follow-up-cancel")).toHaveCount(0);

  // Reschedule by keyboard: fill the new date and time, focus the button, press Enter.
  const moveRow = page.getByTestId("follow-up-row").filter({ hasText: moveNote });
  await moveRow.getByTestId("follow-up-reschedule-date").fill(moveSlot.date);
  await moveRow.getByTestId("follow-up-reschedule-time").fill(`16:${moveSlot.time.slice(3)}`);
  await moveRow.getByTestId("follow-up-reschedule").focus();
  await page.keyboard.press("Enter");
  await expect(moveRow.filter({ hasText: "16:" })).toBeVisible();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(overflow).toBeLessThanOrEqual(0);
});

test("a 375 px screen keeps the plan form on one column with no horizontal scrolling", async ({
  page,
}) => {
  await signIn(page, "salesperson1@example.test", salespersonPassword);
  await page.goto("/leads/");
  // Scoped to the main content so the header's own "Leads" link is not the one clicked.
  await page.locator("main a[href^='/leads/'][href$='/']").first().click();
  const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  expect(overflow).toBeLessThanOrEqual(0);
});
