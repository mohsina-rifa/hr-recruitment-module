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

// The recruiter's job form, filled with invented values; title and openings vary per test.
export async function fillJobForm(page: Page, title: string, openings: string): Promise<void> {
  await page.getByLabel("Title").fill(title);
  await page.getByLabel("Description").fill("Tests the recruitment screens before each release.");
  await page.getByLabel("Department").fill("Quality");
  await page.getByLabel("Location").fill("Chattogram");
  await page.getByLabel("Employment type").selectOption("contract");
  await page.getByLabel("Minimum salary (BDT)").fill("45000");
  await page.getByLabel("Maximum salary (BDT)").fill("65000");
  await page.getByLabel("Openings").fill(openings);
  await page.getByLabel("Deadline").fill(isoDateInDays(30));
}

// From the recruiter panel: open the create form, fill it and save a draft.
export async function createDraftJob(page: Page, title: string, openings: string): Promise<void> {
  await page.getByRole("button", { name: "Create job" }).click();
  await fillJobForm(page, title, openings);
  await page.getByRole("button", { name: "Save job" }).click();
}

// The id the recruiter panel shows for a job, read from its Edit button.
export async function jobIdFromPanel(page: Page, title: string): Promise<string> {
  const edit = page.locator("tr", { hasText: title }).getByRole("button", { name: "Edit" });
  const id = await edit.getAttribute("data-job-id");
  if (!id) {
    throw new Error(`No job titled "${title}" on the recruiter panel.`);
  }
  return id;
}
