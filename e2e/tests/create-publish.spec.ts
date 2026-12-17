import { expect, test } from "@playwright/test";
import { createDraftJob, signInAsRecruiter } from "./helpers";

test("AC1.4.1 and AC1.5.1 recruiter creates a draft, publishes it and sees it published", async ({
  page,
}, testInfo) => {
  const title = `QA Engineer ${testInfo.project.name} ${Date.now()}`;
  await signInAsRecruiter(page);

  await createDraftJob(page, title, "2");

  const row = page.locator("tr", { hasText: title });
  await expect(row).toContainText("Draft");

  await row.getByRole("button", { name: "Publish" }).click();

  await expect(page.locator("tr", { hasText: title })).toContainText("Published");
  await expect(page.locator("tr", { hasText: title }).getByRole("button", { name: "Publish" }))
    .toHaveCount(0);
});

test("AC1.4.2 a refused job keeps every answer and shows the message by the field", async ({
  page,
}, testInfo) => {
  const title = `Refused ${testInfo.project.name} ${Date.now()}`;
  await signInAsRecruiter(page);

  await createDraftJob(page, title, "0");

  await expect(page.locator("#openings-error")).toBeVisible();
  await expect(page.getByLabel("Title")).toHaveValue(title);
  await expect(page.locator("tr", { hasText: title })).toHaveCount(0);
});
