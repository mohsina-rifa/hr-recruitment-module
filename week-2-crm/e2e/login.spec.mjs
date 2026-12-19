import { expect, test } from "@playwright/test";

const email = process.env.SEED_MANAGER_EMAIL ?? "manager@example.test";
const password = process.env.SEED_MANAGER_PASSWORD ?? "";

test("keyboard-only login reaches the main layout", async ({ page }) => {
  await page.goto("/login/");
  // Keyboard only: focus the email field by Tab, then type, Tab, type, Tab, Enter.
  await page.keyboard.press("Tab");
  await page.keyboard.press("Tab");
  await expect(page.getByLabel("Email")).toBeFocused();
  await page.keyboard.type(email);
  await page.keyboard.press("Tab");
  await page.keyboard.type(password);
  await page.keyboard.press("Tab");
  await expect(page.getByRole("button", { name: "Sign in" })).toBeFocused();
  await page.keyboard.press("Enter");

  await expect(page).toHaveURL("/");
  await expect(page.getByRole("heading", { name: /Welcome/ })).toBeVisible();
});

test("main page fits 375 px wide with no horizontal cut-off", async ({ page }) => {
  await page.goto("/login/");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
  await expect(page).toHaveURL("/");

  const scrollWidth = await page.evaluate(() => document.documentElement.scrollWidth);
  expect(scrollWidth).toBeLessThanOrEqual(375);
});
