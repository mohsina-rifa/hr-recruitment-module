import { expect, type Page } from "@playwright/test";

// Invented seed sign-in (see README); the password comes from .env.
export const SEED_RECRUITER = "tanvir@acme.example";

export function seedPassword(): string {
  const password = process.env.SEED_USER_PASSWORD;
  if (!password) {
    throw new Error("Set SEED_USER_PASSWORD in .env (copy .env.example).");
  }
  return password;
}

export async function signIn(page: Page, email: string, password: string): Promise<void> {
  await page.goto("/login");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel("Password").fill(password);
  await page.getByRole("button", { name: "Sign in" }).click();
}

export async function signInAsRecruiter(page: Page): Promise<void> {
  await signIn(page, SEED_RECRUITER, seedPassword());
  await expect(page).toHaveURL(/\/recruiter\/$/);
}

export function isoDateInDays(days: number): string {
  const date = new Date(Date.now() + days * 24 * 60 * 60 * 1000);
  return date.toISOString().slice(0, 10);
}
