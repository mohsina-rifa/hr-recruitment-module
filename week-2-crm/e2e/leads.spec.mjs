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

async function signOut(page) {
  await page.getByTestId("sign-out").click();
  await expect(page).toHaveURL("/login/");
}

test("a manager creates a lead and reassigns it using the keyboard, and each salesperson sees only own leads", async ({
  page,
}) => {
  const leadName = `E2E Lead ${Date.now()}`;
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
  await expect(page.getByTestId("lead-owner-name")).toHaveText("Fake Salesperson One");

  await page.getByLabel("New owner").focus();
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("ArrowDown");
  await page.keyboard.press("Tab");
  await expect(page.getByTestId("reassign-submit")).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(page.getByTestId("reassign-message")).toHaveText(
    "Lead reassigned to Fake Salesperson Two.",
  );
  await expect(page.getByTestId("lead-owner-name")).toHaveText("Fake Salesperson Two");

  const scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(scrollWidth).toBeLessThanOrEqual(375);
  await signOut(page);

  await signIn(page, "salesperson1@example.test", salespersonPassword);
  await page.goto("/leads/");
  await expect(page.getByTestId("create-lead-link")).toHaveCount(0);
  await expect(page.getByTestId("nav-create-lead")).toHaveCount(0);
  await expect(page.getByText(leadName)).toHaveCount(0);
  await signOut(page);

  await signIn(page, "salesperson2@example.test", salespersonPassword);
  await page.goto("/leads/");
  await expect(page.getByText(leadName)).toBeVisible();
  await expect(page.getByText("Owner: Fake Salesperson Two").first()).toBeVisible();
});
