import { expect, test } from "@playwright/test";
import { createDraftJob, isoDateInDays, jobIdFromPanel, signInAsRecruiter } from "./helpers";

test("AC2.5.1 recruiter closes a job now, job seekers see it closed, then reopens it", async ({
  page,
  browser,
}, testInfo) => {
  const title = `Close and reopen ${testInfo.project.name} ${Date.now()}`;
  await signInAsRecruiter(page);
  await createDraftJob(page, title, "2");
  await page.locator("tr", { hasText: title }).getByRole("button", { name: "Publish" }).click();
  await expect(page.locator("tr", { hasText: title })).toContainText("Published");
  const jobId = await jobIdFromPanel(page, title);

  await page.locator("tr", { hasText: title }).getByRole("button", { name: "Close now" }).click();
  await page.getByRole("button", { name: "Yes, close it now" }).click();
  await expect(page.locator("tr", { hasText: title })).toContainText("Closed");

  const visitor = await browser.newContext();
  const jobPage = await visitor.newPage();
  await jobPage.goto(`/jobs/${jobId}`);
  await expect(jobPage.getByTestId("job-closed-notice")).toBeVisible();
  await expect(jobPage.getByTestId("job-apply-section")).toHaveCount(0);

  await page.locator("tr", { hasText: title }).getByRole("button", { name: "Reopen" }).click();
  await page.getByLabel("New deadline").fill(isoDateInDays(10));
  await page.getByRole("button", { name: "Reopen job" }).click();
  await expect(page.locator("tr", { hasText: title })).toContainText("Published");

  await jobPage.reload();
  await expect(jobPage.getByTestId("job-closed-notice")).toHaveCount(0);
  await expect(jobPage.getByTestId("job-apply-section")).toBeVisible();
  await visitor.close();
});

test("AC2.5.2 reopening with a past deadline shows the message beside the field", async ({
  page,
}) => {
  await signInAsRecruiter(page);
  const row = page.locator("tr", { hasText: "Office Administrator" });

  await row.getByRole("button", { name: "Reopen" }).click();
  await page.getByLabel("New deadline").fill(isoDateInDays(-2));
  await page.getByRole("button", { name: "Reopen job" }).click();

  await expect(page.getByTestId("reopen-deadline-error")).toBeVisible();
  await expect(page.locator("tr", { hasText: "Office Administrator" })).toContainText("Closed");
});
