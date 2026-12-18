import { readFileSync } from "node:fs";
import { expect, type Browser, type BrowserContext, type Page, type TestInfo } from "@playwright/test";

// Invented seed sign-in (see README); the password comes from .env.
export const SEED_RECRUITER = "tanvir@acme.example";
export const SEED_INTERVIEWER = "farhana@acme.example";

// Invented seed job (app/jobs/seed.py) that stays open for 14 days after the seed.
const OPEN_SEED_JOB = "Customer Support Lead";
const REAL_PDF = readFileSync(
  new URL("../../app/applications/tests/fixtures/real.pdf", import.meta.url),
);
export const CV_NAME = "invented-applicant-cv.pdf";

// One API call as the signed-in page's user, with its CSRF token; the answer must be a success.
export async function send(page: Page, method: string, url: string, data?: object) {
  const token = (await page.context().cookies()).find((cookie) => cookie.name === "csrftoken");
  const response = await page.request.fetch(url, {
    method,
    headers: { "X-CSRFToken": token?.value ?? "" },
    data,
  });
  expect(response.ok(), await response.text()).toBeTruthy();
  return response.json();
}

async function seedJobId(visitor: BrowserContext): Promise<number> {
  const jobs = await visitor.request.get(`/api/v1/public/jobs?q=${encodeURIComponent(OPEN_SEED_JOB)}`);
  return (await jobs.json()).results[0].id;
}

// Desktop and phone share one database, so each test applies as a new invented person
// through the public apply API, then works with that one applicant. Without a job id the
// person applies to an open seed job.
export async function newApplicant(
  browser: Browser,
  testInfo: TestInfo,
  label: string,
  toJob?: number,
) {
  const name = `${label} ${testInfo.project.name} ${Date.now()}`;
  const visitor = await browser.newContext();
  const page = await visitor.newPage();
  await page.goto("/login");
  const token = (await visitor.cookies()).find((cookie) => cookie.name === "csrftoken")?.value;
  const jobId = toJob ?? (await seedJobId(visitor));
  const response = await visitor.request.post(`/api/v1/public/jobs/${jobId}/applications`, {
    headers: { "X-CSRFToken": token ?? "" },
    multipart: {
      full_name: name,
      email: `${label.replace(/\W/g, "").toLowerCase()}-${testInfo.project.name}-${Date.now()}@example.com`,
      cv: { name: CV_NAME, mimeType: "application/pdf", buffer: REAL_PDF },
    },
  });
  expect(response.status()).toBe(201);
  const applicationId: number = (await response.json()).id;
  await visitor.close();
  return { name, jobId, applicationId };
}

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

// Holds one list's requests until `release()` (so the loading state can be seen), then answers
// its GETs with a server error once `fail()` is called (so the error state can be seen).
export async function holdThenFail(page: Page, path: string) {
  let release: () => void = () => {};
  const held = new Promise<void>((resolve) => {
    release = resolve;
  });
  let failing = false;
  await page.route(
    (url) => url.pathname === path,
    async (route) => {
      if (failing && route.request().method() === "GET") {
        await route.fulfill({ status: 500, contentType: "application/json", body: "{}" });
        return;
      }
      await held;
      await route.continue();
    },
  );
  return {
    release: () => release(),
    fail: () => {
      failing = true;
    },
  };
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
