import { expect, test } from "@playwright/test";

const managerEmail = process.env.SEED_MANAGER_EMAIL ?? "manager@example.test";
const managerPassword = process.env.SEED_MANAGER_PASSWORD ?? "";

async function signIn(page, email, password) {
  await page.goto("/login/");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL("/");
}

test("the manager finds a lead by a Bangla name typed in the search box, by keyboard", async ({
  page,
}) => {
  // Repeat-run isolation: a lead name unique to this run, with Bangla letters.
  const runMarker = `${Date.now()}-${Math.floor(Math.random() * 100000)}`;
  const leadName = `নমুনা খোঁজ ${runMarker}`;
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

  await page.goto("/leads/");
  const search = page.getByTestId("lead-search");
  await search.focus();
  await page.keyboard.type(leadName);
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/q=/);
  const items = page.getByTestId("lead-item");
  await expect(items).toHaveCount(1);
  await expect(items.first()).toContainText(leadName);
  await expect(search).toHaveValue(leadName);
});
