import { readFileSync } from "node:fs";
import { expect, test, type Browser, type Page, type TestInfo } from "@playwright/test";
import { signInAsRecruiter } from "./helpers";

// Invented seed job (app/jobs/seed.py) that stays open for 14 days after the seed.
const OPEN_SEED_JOB = "Customer Support Lead";
const REAL_PDF = readFileSync(
  new URL("../../app/applications/tests/fixtures/real.pdf", import.meta.url),
);
const CV_NAME = "invented-applicant-cv.pdf";

// Desktop and phone share one database, so each test applies as a new invented person
// through the public apply API, then works with that one applicant.
async function newApplicant(browser: Browser, testInfo: TestInfo, label: string) {
  const name = `${label} ${testInfo.project.name} ${Date.now()}`;
  const visitor = await browser.newContext();
  const page = await visitor.newPage();
  await page.goto("/login");
  const token = (await visitor.cookies()).find((cookie) => cookie.name === "csrftoken")?.value;
  const jobs = await visitor.request.get(`/api/v1/public/jobs?q=${encodeURIComponent(OPEN_SEED_JOB)}`);
  const jobId = (await jobs.json()).results[0].id;
  const response = await visitor.request.post(`/api/v1/public/jobs/${jobId}/applications`, {
    headers: { "X-CSRFToken": token ?? "" },
    multipart: {
      full_name: name,
      email: `${label.replace(/\W/g, "").toLowerCase()}-${testInfo.project.name}-${Date.now()}@example.com`,
      cv: { name: CV_NAME, mimeType: "application/pdf", buffer: REAL_PDF },
    },
  });
  expect(response.status()).toBe(201);
  await visitor.close();
  return { name, jobId };
}

async function openApplicants(page: Page, jobId: number): Promise<void> {
  await signInAsRecruiter(page);
  await page.getByRole("link", { name: "Applicants" }).click();
  await expect(page).toHaveURL(/\/recruiter\/applicants/);
  await page.goto(`/recruiter/applicants?job=${jobId}`);
}

function row(page: Page, name: string) {
  return page.getByTestId("applicant-row").filter({ hasText: name });
}

async function move(page: Page, name: string, choice: string, reason = ""): Promise<void> {
  await row(page, name).getByRole("button", { name: "Move" }).click();
  const dialog = page.getByRole("dialog", { name: `Move ${name}` });
  await dialog.getByLabel(choice).check();
  if (reason) {
    await dialog.getByRole("textbox", { name: /^Reason/ }).fill(reason);
  }
  await dialog.getByRole("button", { name: "Send move" }).click();
  await expect(dialog).toBeHidden();
}

test("AC4.2.1 the recruiter moves an applicant forward to Screening", async ({
  page,
  browser,
}, testInfo) => {
  const { name, jobId } = await newApplicant(browser, testInfo, "Forward Applicant");
  await openApplicants(page, jobId);

  await move(page, name, "Forward to Screening");

  await expect(row(page, name)).toContainText("Screening");
});

test("AC4.3.1 and AC4.6.4 a back move without a reason keeps the dialog open with the message beside it", async ({
  page,
  browser,
}, testInfo) => {
  const { name, jobId } = await newApplicant(browser, testInfo, "Back Applicant");
  await openApplicants(page, jobId);
  await move(page, name, "Forward to Screening");

  await row(page, name).getByRole("button", { name: "Move" }).click();
  const dialog = page.getByRole("dialog", { name: `Move ${name}` });
  await dialog.getByLabel("Back to Applied").check();
  await expect(dialog.getByText("(required)")).toBeVisible();
  await dialog.getByRole("button", { name: "Send move" }).click();

  await expect(dialog).toBeVisible();
  await expect(dialog.getByTestId("move-reason-error")).toHaveText("Enter a reason for this move.");
  await dialog.getByRole("textbox", { name: /^Reason/ }).fill("পর্দায় ভুল ধাপে সরানো হয়েছিল।");
  await dialog.getByRole("button", { name: "Send move" }).click();

  await expect(dialog).toBeHidden();
  await expect(row(page, name)).toContainText("Applied");
});

test("AC4.4.1 and AC4.4.3 the recruiter rejects an applicant and undoes the rejection", async ({
  page,
  browser,
}, testInfo) => {
  const { name, jobId } = await newApplicant(browser, testInfo, "Reject Applicant");
  await openApplicants(page, jobId);

  await move(page, name, "Reject");
  await expect(row(page, name)).toContainText("Rejected");
  await move(page, name, "Undo rejection (back to Applied)", "Rejected the wrong person.");

  await expect(row(page, name)).toContainText("Applied");
});

test("AC4.5.1 and AC4.1.6 a recorded withdrawal is final and offers no move", async ({
  page,
  browser,
}, testInfo) => {
  const { name, jobId } = await newApplicant(browser, testInfo, "Withdraw Applicant");
  await openApplicants(page, jobId);

  await move(page, name, "Withdraw", "Took another job.");

  await expect(row(page, name)).toContainText("Withdrawn");
  await expect(row(page, name).getByRole("button", { name: "Move" })).toHaveCount(0);
});

test("AC4.1.10 while a move is sending the dialog shows Moving and cannot be sent twice", async ({
  page,
  browser,
}, testInfo) => {
  const { name, jobId } = await newApplicant(browser, testInfo, "Sending Applicant");
  await openApplicants(page, jobId);
  let release: () => void = () => {};
  const held = new Promise<void>((resolve) => {
    release = resolve;
  });
  await page.route("**/moves", async (route) => {
    await held;
    await route.continue();
  });

  await row(page, name).getByRole("button", { name: "Move" }).click();
  const dialog = page.getByRole("dialog", { name: `Move ${name}` });
  await dialog.getByLabel("Forward to Screening").check();
  await dialog.getByRole("button", { name: "Send move" }).click();

  const sending = dialog.getByRole("button", { name: "Moving…" });
  await expect(sending).toBeDisabled();
  await expect(dialog.getByRole("button", { name: "Cancel" })).toBeDisabled();
  release();
  await expect(dialog).toBeHidden();
  await expect(row(page, name)).toContainText("Screening");
});

test("AC4.7.1 and AC4.9.1 the history panel lists the moves in Dhaka time and the CV downloads", async ({
  page,
  browser,
}, testInfo) => {
  const { name, jobId } = await newApplicant(browser, testInfo, "History Applicant");
  await openApplicants(page, jobId);

  await row(page, name).getByRole("button", { name: "History" }).click();
  let panel = page.getByRole("dialog", { name: `History of ${name}` });
  await expect(panel).toContainText("No moves have been made yet.");
  await panel.getByRole("button", { name: "Close" }).click();

  await move(page, name, "Withdraw", "Moved to another city.");
  await row(page, name).getByRole("button", { name: "History" }).click();
  panel = page.getByRole("dialog", { name: `History of ${name}` });
  await expect(panel.getByTestId("history-entry")).toHaveCount(1);
  await expect(panel.getByTestId("history-entry")).toContainText("Applied → Withdrawn");
  await expect(panel.getByTestId("history-entry")).toContainText("Moved to another city.");
  await expect(panel.getByTestId("history-entry")).toContainText("Tanvir");
  await expect(panel.getByTestId("history-entry")).toContainText("Dhaka time");

  const downloading = page.waitForEvent("download");
  await panel.getByRole("link", { name: "Download CV" }).click();
  const download = await downloading;
  expect(download.suggestedFilename()).toBe(CV_NAME);
});

test("the Move dialog works with the keyboard only and returns focus to its button", async ({
  page,
  browser,
}, testInfo) => {
  const { name, jobId } = await newApplicant(browser, testInfo, "Keyboard Applicant");
  await openApplicants(page, jobId);
  const moveButton = row(page, name).getByRole("button", { name: "Move" });

  await moveButton.focus();
  await page.keyboard.press("Enter");
  const dialog = page.getByRole("dialog", { name: `Move ${name}` });
  await expect(dialog).toBeVisible();
  await expect(dialog.getByLabel("Forward to Screening")).toBeFocused();
  await page.keyboard.press("Escape");

  await expect(dialog).toBeHidden();
  await expect(moveButton).toBeFocused();

  await page.keyboard.press("Enter");
  await expect(dialog.getByLabel("Forward to Screening")).toBeFocused();
  await page.keyboard.press("Space");
  await dialog.getByRole("button", { name: "Send move" }).focus();
  await page.keyboard.press("Enter");
  await expect(dialog).toBeHidden();
  await expect(row(page, name)).toContainText("Screening");
});

test("the applicants panel is readable at 360 px wide", async ({ page, browser }, testInfo) => {
  const { name, jobId } = await newApplicant(browser, testInfo, "Narrow Applicant");
  await page.setViewportSize({ width: 360, height: 740 });
  await openApplicants(page, jobId);

  await expect(row(page, name)).toBeVisible();
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(0);
  await expect(page.getByRole("heading", { name: "Applicants", exact: true })).toBeVisible();
});
