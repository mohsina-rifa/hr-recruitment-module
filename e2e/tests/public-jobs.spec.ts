import { expect, test } from "@playwright/test";
import { jobIdFromPanel, signInAsRecruiter } from "./helpers";

// Invented seed jobs (app/jobs/seed.py): one open, one closed by hand.
const OPEN_SEED_JOB = "Customer Support Lead";
const CLOSED_SEED_JOB = "Office Administrator";

test("AC2.3.1 and AC2.3.2 a search lives in the link, survives a reload and opens the same elsewhere", async ({
  page,
  browser,
}) => {
  await page.goto("/");
  await page.getByLabel("Keyword").fill("support");
  await page.getByLabel("Department").selectOption("Support");
  await page.getByRole("button", { name: "Search" }).click();

  await expect(page).toHaveURL(/[?&]q=support/);
  await expect(page).toHaveURL(/[?&]department=Support/);
  const results = page.getByTestId("job-card");
  await expect(results).toHaveCount(1);
  await expect(results.first()).toContainText(OPEN_SEED_JOB);

  await page.reload();
  await expect(page.getByLabel("Keyword")).toHaveValue("support");
  await expect(page.getByLabel("Department")).toHaveValue("Support");
  await expect(page.getByTestId("job-card")).toHaveCount(1);

  const other = await browser.newContext();
  const shared = await other.newPage();
  await shared.goto(page.url());
  await expect(shared.getByTestId("job-card")).toHaveCount(1);
  await expect(shared.getByTestId("job-card").first()).toContainText(OPEN_SEED_JOB);
  await other.close();
});

test("AC2.3.4 and AC2.3.6 a closed job's page says so in words and shows no apply form", async ({
  page,
  browser,
}) => {
  await signInAsRecruiter(page);
  const jobId = await jobIdFromPanel(page, CLOSED_SEED_JOB);

  const visitor = await browser.newContext();
  const jobPage = await visitor.newPage();
  await jobPage.goto(`/jobs/${jobId}`);

  await expect(jobPage.getByRole("heading", { level: 1 })).toHaveText(CLOSED_SEED_JOB);
  await expect(jobPage.getByTestId("job-closed-notice")).toContainText(
    "This job was closed by the recruiter",
  );
  await expect(jobPage.getByTestId("job-apply-section")).toHaveCount(0);
  await visitor.close();
});

test("AC2.1.6 at 360 px every job's title, location and deadline are readable without sideways scrolling", async ({
  page,
}) => {
  await page.setViewportSize({ width: 360, height: 800 });
  await page.goto("/");

  const cards = page.getByTestId("job-card");
  await expect(cards.first()).toBeVisible();
  for (const card of await cards.all()) {
    // Cards below the fold are scrolled to first, so the ratio check measures width, not page length.
    await card.scrollIntoViewIfNeeded();
    await expect(card.getByTestId("job-card-title")).toBeInViewport({ ratio: 1 });
    await expect(card.getByTestId("job-card-location")).toBeVisible();
    await expect(card.getByTestId("job-card-deadline")).toBeVisible();
  }
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth - document.documentElement.clientWidth,
  );
  expect(overflow).toBeLessThanOrEqual(0);
});

test("AC2.1.7 a keyboard user reaches every job link and the pager", async ({ page }) => {
  await page.goto("/?page_size=1");
  const jobLink = page.getByTestId("job-card-title").locator("a");
  const next = page.getByRole("link", { name: "Next page" });

  let reachedJob = false;
  let reachedNext = false;
  for (let step = 0; step < 40 && !reachedNext; step += 1) {
    await page.keyboard.press("Tab");
    reachedJob ||= await jobLink.evaluate((link) => link === document.activeElement);
    reachedNext = await next.evaluate((link) => link === document.activeElement);
  }

  expect(reachedJob).toBe(true);
  expect(reachedNext).toBe(true);
  await page.keyboard.press("Enter");
  await expect(page).toHaveURL(/[?&]page=2/);
  await expect(page).toHaveURL(/[?&]page_size=1/);
});

test("AC2.1.8 with JavaScript off the jobs, filters and pager still work", async ({ browser }) => {
  const noScript = await browser.newContext({ javaScriptEnabled: false });
  const page = await noScript.newPage();

  await page.goto("/?page_size=1");
  await expect(page.getByTestId("job-card")).toHaveCount(1);
  await page.getByRole("link", { name: "Next page" }).click();
  await expect(page).toHaveURL(/[?&]page=2/);
  await expect(page.getByTestId("job-card")).toHaveCount(1);

  await page.getByLabel("Keyword").fill("support");
  await page.getByRole("button", { name: "Search" }).click();
  await expect(page.getByTestId("job-card")).toHaveCount(1);
  await expect(page.getByTestId("job-card").first()).toContainText(OPEN_SEED_JOB);
  await noScript.close();
});
