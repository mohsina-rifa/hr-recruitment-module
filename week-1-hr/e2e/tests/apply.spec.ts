import { readFileSync } from "node:fs";
import { expect, test, type Page, type TestInfo } from "@playwright/test";

// Invented seed job (app/jobs/seed.py) that stays open for 14 days after the seed.
const OPEN_SEED_JOB = "Customer Support Lead";
const REAL_PDF = readFileSync(
  new URL("../../app/applications/tests/fixtures/real.pdf", import.meta.url),
);
const PNG = readFileSync(new URL("../../app/applications/tests/fixtures/image.png", import.meta.url));
const CONFIRMATION = "Thank you. Your application has been received.";

// Desktop and phone share one database, so each test applies as a different person.
function uniqueEmail(testInfo: TestInfo): string {
  return `applicant-${testInfo.project.name}-${testInfo.workerIndex}-${Date.now()}@example.com`;
}

async function openSeedJob(page: Page): Promise<void> {
  await page.goto("/");
  await page.getByRole("link", { name: OPEN_SEED_JOB }).click();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(OPEN_SEED_JOB);
}

async function fillAnswers(page: Page, email: string, file: { name: string; buffer: Buffer }) {
  await page.getByLabel("Full name").fill("নুসরাত জাহান");
  await page.getByLabel("Email").fill(email);
  await page.getByLabel(/^CV/).setInputFiles({ mimeType: "application/pdf", ...file });
}

function countApplyRequests(page: Page): () => number {
  let sent = 0;
  page.on("request", (request) => {
    if (request.url().includes("/applications") || request.url().endsWith("/apply")) {
      sent += 1;
    }
  });
  return () => sent;
}

test("AC3.4.1 a 6 MB file is refused in the browser and nothing is uploaded", async ({
  page,
}, testInfo) => {
  await openSeedJob(page);
  const sent = countApplyRequests(page);
  await fillAnswers(page, uniqueEmail(testInfo), {
    name: "cv.pdf",
    buffer: Buffer.alloc(6 * 1024 * 1024),
  });

  await page.getByRole("button", { name: "Apply" }).click();

  await expect(page.getByTestId("apply-cv-error")).toHaveText("Your CV must be 5 MB or smaller.");
  await expect(page.getByLabel(/^CV/)).toBeFocused();
  expect(sent()).toBe(0);
});

test("AC3.4.2 a .jpg file asks for PDF or DOCX beside the CV field", async ({ page }, testInfo) => {
  await openSeedJob(page);
  const sent = countApplyRequests(page);
  await fillAnswers(page, uniqueEmail(testInfo), { name: "photo.jpg", buffer: PNG });

  await page.getByRole("button", { name: "Apply" }).click();

  await expect(page.getByTestId("apply-cv-error")).toHaveText("Please choose a PDF or DOCX file.");
  expect(sent()).toBe(0);
});

test("AC3.4.3 and AC3.4.5 a renamed file refused by the server keeps the answers and focuses the CV field", async ({
  page,
}, testInfo) => {
  await openSeedJob(page);
  const email = uniqueEmail(testInfo);
  await fillAnswers(page, email, { name: "cv.pdf", buffer: PNG });

  await page.getByRole("button", { name: "Apply" }).click();

  const cv = page.getByLabel(/^CV/);
  await expect(page.getByTestId("apply-cv-error")).toHaveText("Please choose a PDF or DOCX file.");
  await expect(cv).toBeFocused();
  await expect(cv).toHaveAttribute("aria-describedby", "apply-cv-error");
  await expect(cv).toHaveAttribute("aria-invalid", "true");
  await expect(page.getByLabel("Full name")).toHaveValue("নুসরাত জাহান");
  await expect(page.getByLabel("Email")).toHaveValue(email);
});

test("AC3.4.7 and AC3.4.6 the button shows a sending state, then the confirmation replaces the form", async ({
  page,
}, testInfo) => {
  await openSeedJob(page);
  let release: () => void = () => {};
  const held = new Promise<void>((resolve) => {
    release = resolve;
  });
  await page.route("**/applications", async (route) => {
    await held;
    await route.continue();
  });
  await fillAnswers(page, uniqueEmail(testInfo), { name: "cv.pdf", buffer: REAL_PDF });

  await page.getByRole("button", { name: "Apply" }).click();

  const button = page.getByTestId("apply-submit");
  await expect(button).toHaveText("Sending…");
  await expect(button).toBeDisabled();
  release();
  await expect(page.getByTestId("apply-confirmation")).toHaveText(CONFIRMATION);
  await expect(page.getByTestId("apply-form")).toBeHidden();
});

test("AC3.4.4 applying twice says the person has already applied and keeps the answers", async ({
  page,
}, testInfo) => {
  await openSeedJob(page);
  const email = uniqueEmail(testInfo);
  await fillAnswers(page, email, { name: "cv.pdf", buffer: REAL_PDF });
  await page.getByRole("button", { name: "Apply" }).click();
  await expect(page.getByTestId("apply-confirmation")).toBeVisible();

  await page.reload();
  await fillAnswers(page, email.toUpperCase(), { name: "cv.pdf", buffer: REAL_PDF });
  await page.getByRole("button", { name: "Apply" }).click();

  await expect(page.getByTestId("apply-message")).toHaveText(
    "You have already applied for this job.",
  );
  await expect(page.getByLabel("Email")).toHaveValue(email.toUpperCase());
  await expect(page.getByLabel("Full name")).toHaveValue("নুসরাত জাহান");
});

test("with JavaScript off the form still applies and the job page shows the confirmation", async ({
  browser,
}, testInfo) => {
  const noScript = await browser.newContext({ javaScriptEnabled: false });
  const page = await noScript.newPage();
  await openSeedJob(page);
  await fillAnswers(page, uniqueEmail(testInfo), { name: "cv.pdf", buffer: REAL_PDF });

  await page.getByRole("button", { name: "Apply" }).click();

  await expect(page).toHaveURL(/\/jobs\/\d+$/);
  await expect(page.getByTestId("apply-confirmation")).toHaveText(CONFIRMATION);
  await noScript.close();
});
