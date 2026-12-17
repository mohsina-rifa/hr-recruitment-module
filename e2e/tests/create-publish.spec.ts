import { expect, test, type Page } from "@playwright/test";
import { isoDateInDays, signInAsRecruiter } from "./helpers";

async function fillJobForm(page: Page, title: string, openings: string): Promise<void> {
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

test("AC1.4.1 and AC1.5.1 recruiter creates a draft, publishes it and sees it published", async ({
  page,
}, testInfo) => {
  const title = `QA Engineer ${testInfo.project.name} ${Date.now()}`;
  await signInAsRecruiter(page);

  await page.getByRole("button", { name: "Create job" }).click();
  await fillJobForm(page, title, "2");
  await page.getByRole("button", { name: "Save job" }).click();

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

  await page.getByRole("button", { name: "Create job" }).click();
  await fillJobForm(page, title, "0");
  await page.getByRole("button", { name: "Save job" }).click();

  await expect(page.locator("#openings-error")).toBeVisible();
  await expect(page.getByLabel("Title")).toHaveValue(title);
  await expect(page.locator("tr", { hasText: title })).toHaveCount(0);
});
