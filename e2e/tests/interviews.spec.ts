import { expect, test, type Browser, type Page, type TestInfo } from "@playwright/test";
import {
  SEED_INTERVIEWER,
  newApplicant,
  seedPassword,
  signIn,
  signInAsRecruiter,
} from "./helpers";

const FARHANA = "Farhana Islam";

// A Sunday-to-Thursday date in Dhaka, `days` from today (moved forward past a weekend).
// Desktop and phone share one database, so each project books its own days. Moving past a
// weekend can land two tests on the same date, so each test also books its own hours.
function workingDay(testInfo: TestInfo, days: number): string {
  const offset = testInfo.project.name === "phone" ? 100 : 0;
  const shift = days < 0 ? days - offset : days + offset;
  const dhakaNow = new Date(Date.now() + 6 * 60 * 60 * 1000);
  const day = new Date(
    Date.UTC(dhakaNow.getUTCFullYear(), dhakaNow.getUTCMonth(), dhakaNow.getUTCDate() + shift),
  );
  while (day.getUTCDay() === 5 || day.getUTCDay() === 6) {
    day.setUTCDate(day.getUTCDate() + 1);
  }
  return day.toISOString().slice(0, 10);
}

async function send(page: Page, method: string, url: string, data?: object) {
  const token = (await page.context().cookies()).find((cookie) => cookie.name === "csrftoken");
  const response = await page.request.fetch(url, {
    method,
    headers: { "X-CSRFToken": token?.value ?? "" },
    data,
  });
  expect(response.ok(), await response.text()).toBeTruthy();
  return response.json();
}

// A new applicant moved to Interview through the API by the signed-in recruiter.
async function applicantAtInterview(page: Page, browser: Browser, testInfo: TestInfo, label: string) {
  const applicant = await newApplicant(browser, testInfo, label);
  const moves = `/api/v1/applications/${applicant.applicationId}/moves`;
  await send(page, "POST", moves, { to_step: "screening", version: 1 });
  await send(page, "POST", moves, { to_step: "interview", version: 2 });
  return applicant;
}

async function interviewerId(page: Page, name: string): Promise<number> {
  const list = await send(page, "GET", "/api/v1/users?role=interviewer");
  return list.results.find((row: { name: string }) => row.name === name).id;
}

async function book(page: Page, applicationId: number, day: string, from: string, to: string) {
  return send(page, "POST", "/api/v1/interviews", {
    application: applicationId,
    interviewer: await interviewerId(page, FARHANA),
    starts_at: `${day}T${from}:00+06:00`,
    ends_at: `${day}T${to}:00+06:00`,
  });
}

async function fillSlot(page: Page, dialogName: string, day: string, from: string, to: string) {
  const dialog = page.getByRole("dialog", { name: dialogName });
  await dialog.getByLabel("Interviewer").selectOption({ label: FARHANA });
  await dialog.getByLabel("Start date").fill(day);
  await dialog.getByLabel("Start time").fill(from);
  await dialog.getByLabel("End date").fill(day);
  await dialog.getByLabel("End time").fill(to);
  return dialog;
}

function applicantRow(page: Page, name: string) {
  return page.getByTestId("applicant-row").filter({ hasText: name });
}

function interviewRow(page: Page, name: string) {
  return page.getByTestId("interview-row").filter({ hasText: name });
}

async function signInAsFarhana(browser: Browser): Promise<Page> {
  const page = await browser.newPage();
  await signIn(page, SEED_INTERVIEWER, seedPassword());
  await expect(page).toHaveURL(/\/my\/interviews$/);
  return page;
}

test("AC5.1.1 a recruiter schedules an interview from the Applicants page", async ({
  page,
  browser,
}, testInfo) => {
  await signInAsRecruiter(page);
  const { name, jobId } = await applicantAtInterview(page, browser, testInfo, "Schedule Applicant");
  const day = workingDay(testInfo, 20);
  await page.goto(`/recruiter/applicants?job=${jobId}`);

  await applicantRow(page, name).getByRole("button", { name: "Schedule interview" }).click();
  const dialog = await fillSlot(page, `Schedule an interview for ${name}`, day, "10:00", "11:00");
  await dialog.getByRole("button", { name: "Schedule", exact: true }).click();
  await expect(dialog).toBeHidden();

  await page.getByRole("link", { name: "Interviews" }).click();
  await expect(page).toHaveURL(/\/recruiter\/interviews/);
  await expect(interviewRow(page, name)).toContainText("10:00 to 11:00 (Dhaka time)");
  await expect(interviewRow(page, name)).toContainText("Scheduled");
});

test("AC5.2.2 a clash keeps the Schedule dialog open with the message", async ({
  page,
  browser,
}, testInfo) => {
  await signInAsRecruiter(page);
  const first = await applicantAtInterview(page, browser, testInfo, "Booked Applicant");
  const second = await applicantAtInterview(page, browser, testInfo, "Clash Applicant");
  const day = workingDay(testInfo, 21);
  await book(page, first.applicationId, day, "12:00", "13:00");
  await page.goto(`/recruiter/applicants?job=${second.jobId}`);

  await applicantRow(page, second.name).getByRole("button", { name: "Schedule interview" }).click();
  const dialog = await fillSlot(
    page,
    `Schedule an interview for ${second.name}`,
    day,
    "12:30",
    "13:30",
  );
  await dialog.getByRole("button", { name: "Schedule", exact: true }).click();

  await expect(dialog.getByTestId("slot-message")).toHaveText("The interviewer is busy at that time.");
  await expect(dialog).toBeVisible();
});

test("AC5.4.1 and AC5.4.7 the recruiter reschedules and then cancels with a reason", async ({
  page,
  browser,
}, testInfo) => {
  await signInAsRecruiter(page);
  const { name, applicationId } = await applicantAtInterview(page, browser, testInfo, "Change Applicant");
  const day = workingDay(testInfo, 22);
  await book(page, applicationId, day, "08:00", "09:00");
  await page.goto("/recruiter/interviews?status=scheduled");

  await interviewRow(page, name).getByRole("button", { name: "Reschedule" }).click();
  const reschedule = page.getByRole("dialog", { name: `Reschedule the interview with ${name}` });
  await expect(reschedule.getByLabel("Start date")).toHaveValue(day);
  await reschedule.getByLabel("Start time").fill("14:00");
  await reschedule.getByLabel("End time").fill("15:00");
  await reschedule.getByRole("button", { name: "Save new time" }).click();
  await expect(reschedule).toBeHidden();
  await expect(interviewRow(page, name)).toContainText("14:00 to 15:00 (Dhaka time)");

  await interviewRow(page, name).getByRole("button", { name: "Cancel interview" }).click();
  const cancel = page.getByRole("dialog", { name: `Cancel the interview with ${name}` });
  await cancel.getByLabel("Reason (optional)").fill("প্রার্থী সময় বদলাতে বলেছেন।");
  await cancel.getByRole("button", { name: "Cancel interview" }).click();
  await expect(cancel).toBeHidden();
  await expect(interviewRow(page, name)).toContainText("Cancelled");
  await expect(interviewRow(page, name).getByRole("button", { name: "Reschedule" })).toHaveCount(0);
});

test("AC5.5.4 an interviewer completes a past interview with a note on My interviews", async ({
  page,
  browser,
}, testInfo) => {
  await signInAsRecruiter(page);
  const { name, applicationId } = await applicantAtInterview(page, browser, testInfo, "Done Applicant");
  await book(page, applicationId, workingDay(testInfo, -10), "10:00", "11:00");
  const farhana = await signInAsFarhana(browser);

  const row = farhana.getByTestId("my-interview-row").filter({ hasText: name });
  await row.getByRole("button", { name: "Complete" }).click();
  const dialog = farhana.getByRole("dialog", { name: `Complete the interview with ${name}` });
  await dialog.getByRole("button", { name: "Mark completed" }).click();
  await expect(dialog.getByTestId("note-error")).toHaveText("Write a note about the interview.");
  await dialog.getByLabel("Note (required)").fill("ভালো উত্তর দিয়েছেন।");
  await dialog.getByRole("button", { name: "Mark completed" }).click();

  await expect(dialog).toBeHidden();
  await expect(row).toContainText("Completed");
  await expect(row).toContainText("ভালো উত্তর দিয়েছেন।");
  await farhana.close();
});

test("AC5.5.8 My interviews is readable at 360 px and works with the keyboard only", async ({
  page,
  browser,
}, testInfo) => {
  await signInAsRecruiter(page);
  const { name, applicationId } = await applicantAtInterview(page, browser, testInfo, "Keyboard Applicant");
  await book(page, applicationId, workingDay(testInfo, -12), "13:00", "14:00");
  const farhana = await signInAsFarhana(browser);
  await farhana.setViewportSize({ width: 360, height: 740 });

  const row = farhana.getByTestId("my-interview-row").filter({ hasText: name });
  await expect(row).toBeVisible();
  const overflow = await farhana.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(0);

  const complete = row.getByRole("button", { name: "Complete" });
  await complete.focus();
  await farhana.keyboard.press("Enter");
  const dialog = farhana.getByRole("dialog", { name: `Complete the interview with ${name}` });
  await expect(dialog.getByLabel("Note (required)")).toBeFocused();
  await farhana.keyboard.press("Escape");
  await expect(dialog).toBeHidden();
  await expect(complete).toBeFocused();

  await farhana.keyboard.press("Enter");
  await farhana.keyboard.type("Clear answers.");
  await farhana.keyboard.press("Tab");
  await expect(dialog.getByRole("button", { name: "Mark completed" })).toBeFocused();
  await farhana.keyboard.press("Enter");
  await expect(dialog).toBeHidden();
  await expect(row).toContainText("Completed");
  await farhana.close();
});

test("AC5.4.12, AC5.4.13 and AC5.5.12 the lists show their loading and error states", async ({
  page,
  browser,
}) => {
  await signInAsRecruiter(page);
  await page.goto("/recruiter/interviews");
  let release: () => void = () => {};
  const held = new Promise<void>((resolve) => {
    release = resolve;
  });
  let failing = false;
  await page.route(
    (url) => url.pathname === "/api/v1/interviews",
    async (route) => {
      if (failing) {
        await route.fulfill({ status: 500, contentType: "application/json", body: "{}" });
        return;
      }
      await held;
      await route.continue();
    },
  );

  await page.getByLabel("Status").selectOption("scheduled");
  await page.getByRole("button", { name: "Show interviews" }).click();
  await expect(page.getByText("Loading interviews…")).toBeVisible();
  release();
  await expect(page.getByText("Loading interviews…")).toBeHidden();

  failing = true;
  await page.getByRole("button", { name: "Show interviews" }).click();
  await expect(page.getByText("The interviews could not be loaded. Please try again.")).toBeVisible();

  const farhana = await browser.newPage();
  await farhana.route("**/api/v1/my/interviews*", (route) =>
    route.fulfill({ status: 500, contentType: "application/json", body: "{}" }),
  );
  await signIn(farhana, SEED_INTERVIEWER, seedPassword());
  await expect(farhana.getByText("Your interviews could not be loaded. Please try again.")).toBeVisible();
  await expect(farhana.getByRole("heading", { name: "My interviews" })).toBeVisible();
  await farhana.close();
});
