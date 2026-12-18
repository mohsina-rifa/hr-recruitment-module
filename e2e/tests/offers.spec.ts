import { expect, test, type Browser, type Page, type TestInfo } from "@playwright/test";
import {
  SEED_INTERVIEWER,
  holdThenFail,
  isoDateInDays,
  newApplicant,
  seedPassword,
  send,
  signIn,
  signInAsRecruiter,
} from "./helpers";

// Each test makes its own job with room for several offers, so hiring here never fills a job
// that another test applies to. Desktop and phone share one database.
async function newJob(page: Page, testInfo: TestInfo, label: string, salary = [45000, 65000]) {
  const job = await send(page, "POST", "/api/v1/jobs", {
    title: `${label} ${testInfo.project.name} ${Date.now()}`,
    description: "Invented job for the offer browser tests.",
    department: "Engineering",
    location: "Dhaka",
    employment_type: "permanent",
    salary_min: salary[0],
    salary_max: salary[1],
    openings: 3,
    deadline: isoDateInDays(60),
  });
  await send(page, "POST", `/api/v1/jobs/${job.id}/publish`);
  return job.id as number;
}

// A Sunday-to-Thursday date in Dhaka well in the past, its own for each test and project, so
// Farhana's Completed interviews never overlap. Tests are 3 days apart: a Friday or Saturday
// moves back at most 2 days, so it never lands on the previous test's day.
let pastDays = 0;
function pastWorkingDay(testInfo: TestInfo): string {
  pastDays += 1;
  const offset = (testInfo.project.name === "phone" ? 400 : 200) + pastDays * 3;
  const day = new Date(Date.now() - offset * 24 * 60 * 60 * 1000);
  while (day.getUTCDay() === 5 || day.getUTCDay() === 6) {
    day.setUTCDate(day.getUTCDate() - 1);
  }
  return day.toISOString().slice(0, 10);
}

// An applicant moved to Offer the real way: screening, interview, a past interview that
// Farhana completes, then the move to Offer.
async function applicantAtOffer(page: Page, browser: Browser, testInfo: TestInfo, label: string, jobId: number) {
  const applicant = await newApplicant(browser, testInfo, label, jobId);
  const moves = `/api/v1/applications/${applicant.applicationId}/moves`;
  await send(page, "POST", moves, { to_step: "screening", version: 1 });
  await send(page, "POST", moves, { to_step: "interview", version: 2 });
  const users = await send(page, "GET", "/api/v1/users?role=interviewer");
  const farhanaId = users.results.find((row: { name: string }) => row.name === "Farhana Islam").id;
  const day = pastWorkingDay(testInfo);
  const interview = await send(page, "POST", "/api/v1/interviews", {
    application: applicant.applicationId,
    interviewer: farhanaId,
    starts_at: `${day}T15:00:00+06:00`,
    ends_at: `${day}T16:00:00+06:00`,
  });
  const farhana = await browser.newPage();
  await signIn(farhana, SEED_INTERVIEWER, seedPassword());
  await expect(farhana).toHaveURL(/\/my\/interviews$/);
  await send(farhana, "POST", `/api/v1/my/interviews/${interview.id}/complete`, { note: "Clear answers." });
  await farhana.close();
  await send(page, "POST", moves, { to_step: "offer", version: 3 });
  return applicant;
}

function applicantRow(page: Page, name: string) {
  return page.getByTestId("applicant-row").filter({ hasText: name });
}

async function openOffers(page: Page, jobId: number, name: string) {
  await page.goto(`/recruiter/applicants?job=${jobId}`);
  await applicantRow(page, name).getByRole("button", { name: "Offers" }).click();
  return page.getByRole("dialog", { name: `Offers for ${name}` });
}

test("AC6.1.1, AC6.3.2, AC6.4.1 and AC6.9.1 a recruiter creates, sends and records Accepted, then hires", async ({
  page,
  browser,
}, testInfo) => {
  await signInAsRecruiter(page);
  const jobId = await newJob(page, testInfo, "Offer Flow Job");
  const { name } = await applicantAtOffer(page, browser, testInfo, "Offer Applicant", jobId);

  const dialog = await openOffers(page, jobId, name);
  await expect(dialog.getByText("No offers yet.")).toBeVisible();
  await dialog.getByRole("button", { name: "Create offer" }).click();
  await dialog.getByLabel("Salary (BDT)").fill("50000");
  await dialog.getByRole("button", { name: "Create draft offer" }).click();
  const offer = dialog.getByTestId("offer-item");
  await expect(offer).toContainText("Draft");
  await expect(offer).toContainText("50,000 BDT");

  await offer.getByRole("button", { name: "Send" }).click();
  await dialog.getByLabel("Expiry date (Dhaka)").fill(isoDateInDays(14));
  await dialog.getByRole("button", { name: "Send offer" }).click();
  await expect(offer).toContainText("Sent");

  await offer.getByRole("button", { name: "Record response" }).click();
  await dialog.getByLabel("Accepted").check();
  await dialog.getByRole("button", { name: "Save response" }).click();
  await expect(offer).toContainText("Accepted");
  await dialog.getByRole("button", { name: "Close" }).click();
  await expect(dialog).toBeHidden();

  await applicantRow(page, name).getByRole("button", { name: "Move" }).click();
  const move = page.getByRole("dialog", { name: `Move ${name}` });
  await move.getByLabel("Forward to Hired").check();
  await move.getByRole("button", { name: "Send move" }).click();
  await expect(move).toBeHidden();
  await expect(applicantRow(page, name)).toContainText("Hired");
});

test("AC6.2.1, AC6.2.4 and AC6.2.5 a changed salary range is warned about in words, again before sending", async ({
  page,
  browser,
}, testInfo) => {
  await signInAsRecruiter(page);
  const jobId = await newJob(page, testInfo, "Changed Terms Job");
  const { name } = await applicantAtOffer(page, browser, testInfo, "Warned Applicant", jobId);
  await send(page, "PATCH", `/api/v1/jobs/${jobId}`, { salary_min: 50000, salary_max: 70000 });

  const dialog = await openOffers(page, jobId, name);
  await dialog.getByRole("button", { name: "Create offer" }).click();
  await dialog.getByLabel("Salary (BDT)").fill("55000");
  await dialog.getByRole("button", { name: "Create draft offer" }).click();
  const warning =
    "The job's salary range has changed: the applicant applied under 45,000–65,000 BDT; it is now 50,000–70,000 BDT.";
  await expect(dialog.getByTestId("offer-item")).toContainText(warning);

  await dialog.getByTestId("offer-item").getByRole("button", { name: "Send" }).click();
  await expect(dialog.getByTestId("send-warnings")).toContainText(warning);
});

test("AC6.10.1 rejecting the applicant withdraws the sent offer, shown on the Offers page", async ({
  page,
  browser,
}, testInfo) => {
  await signInAsRecruiter(page);
  const jobId = await newJob(page, testInfo, "Rejected Offer Job");
  const { name, applicationId } = await applicantAtOffer(page, browser, testInfo, "Rejected Applicant", jobId);
  const offer = await send(page, "POST", `/api/v1/applications/${applicationId}/offers`, {
    salary: 50000,
    expires_on: isoDateInDays(10),
  });
  await send(page, "POST", `/api/v1/offers/${offer.id}/send`);

  await page.goto(`/recruiter/applicants?job=${jobId}`);
  await applicantRow(page, name).getByRole("button", { name: "Move" }).click();
  const move = page.getByRole("dialog", { name: `Move ${name}` });
  await move.getByLabel("Reject").check();
  await move.getByRole("button", { name: "Send move" }).click();
  await expect(applicantRow(page, name)).toContainText("Rejected");

  await page.getByRole("link", { name: "Offers" }).click();
  await expect(page).toHaveURL(/\/recruiter\/offers/);
  await page.getByLabel("Job").selectOption({ value: String(jobId) });
  await page.getByRole("button", { name: "Show offers" }).click();
  await expect(page.getByTestId("offer-row").filter({ hasText: name })).toContainText("Withdrawn");
});

test("AC6.8.1, AC6.8.2 and AC6.8.3 the printed letter shows only the letter, with Bangla intact", async ({
  page,
  browser,
}, testInfo) => {
  await signInAsRecruiter(page);
  const jobId = await newJob(page, testInfo, "Letter Job");
  const { name, applicationId } = await applicantAtOffer(page, browser, testInfo, "নুসরাত জাহান", jobId);
  const offer = await send(page, "POST", `/api/v1/applications/${applicationId}/offers`, {
    salary: 60000,
    expires_on: isoDateInDays(10),
  });
  const banglaClause = offer.clauses.find((clause: { body: string }) => /[ঀ-৿]/.test(clause.body));

  await page.goto(`/offers/${offer.id}/letter`);
  const letter = page.getByTestId("offer-letter");
  await expect(letter).toContainText(name);
  await expect(letter).toContainText("60,000 BDT");
  await expect(letter).toContainText(banglaClause.body);

  await page.emulateMedia({ media: "print" });
  await expect(letter).toBeVisible();
  await expect(page.locator(".site-header")).toBeHidden();
  await expect(page.getByRole("navigation", { name: "Letter actions" })).toBeHidden();
  const text = await letter.innerText();
  expect(text).toContain(name);
  expect(text).not.toContain("�");
  const font = await letter.evaluate((element) => getComputedStyle(element).fontFamily);
  expect(font).toContain("Noto Sans Bengali");
});

test("AC6.1.7, AC6.1.9 and AC6.1.10 the offers panel works with the keyboard and shows its states", async ({
  page,
  browser,
}, testInfo) => {
  await signInAsRecruiter(page);
  const jobId = await newJob(page, testInfo, "Keyboard Offer Job");
  const { name, applicationId } = await applicantAtOffer(page, browser, testInfo, "Keyboard Offer Applicant", jobId);
  const list = await holdThenFail(page, `/api/v1/applications/${applicationId}/offers`);
  await page.goto(`/recruiter/applicants?job=${jobId}`);

  const offersButton = applicantRow(page, name).getByRole("button", { name: "Offers" });
  await offersButton.focus();
  await page.keyboard.press("Enter");
  const dialog = page.getByRole("dialog", { name: `Offers for ${name}` });
  await expect(dialog.getByText("Loading offers…")).toBeVisible();
  list.release();
  await expect(dialog.getByText("No offers yet.")).toBeVisible();
  const create = dialog.getByRole("button", { name: "Create offer" });
  await expect(create).toBeFocused();
  await page.keyboard.press("Enter");
  await expect(dialog.getByLabel("Salary (BDT)")).toBeFocused();
  await page.keyboard.type("50000");
  await page.keyboard.press("Enter");
  await expect(dialog.getByTestId("offer-item")).toContainText("Draft");
  await page.keyboard.press("Escape");
  await expect(dialog).toBeHidden();
  await expect(offersButton).toBeFocused();

  list.fail();
  await page.keyboard.press("Enter");
  await expect(dialog.getByText("The offers could not be loaded. Please try again.")).toBeVisible();
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(0);
});
