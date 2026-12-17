import { expect, test } from "@playwright/test";
import { SEED_RECRUITER, signIn, signInAsRecruiter } from "./helpers";

test("AC1.2.1 recruiter signs in and lands on the jobs panel", async ({ page }) => {
  await signInAsRecruiter(page);

  await expect(page.getByRole("heading", { name: "Jobs" })).toBeVisible();
  await expect(page.getByRole("button", { name: "Sign out" })).toBeVisible();
});

test("AC1.2.3 a wrong password shows the general message and keeps the email", async ({
  page,
}) => {
  await signIn(page, SEED_RECRUITER, "not-the-password");

  await expect(page.getByRole("alert")).toHaveText("The email or password is not correct.");
  await expect(page.getByLabel("Email")).toHaveValue(SEED_RECRUITER);
  await expect(page).toHaveURL(/\/login$/);
});

test("AC1.2.6 signing out returns to the sign-in page", async ({ page }) => {
  await signInAsRecruiter(page);

  await page.getByRole("button", { name: "Sign out" }).click();

  await expect(page).toHaveURL(/\/login$/);
  await page.goto("/recruiter/");
  await expect(page).toHaveURL(/\/login\?next=/);
});
