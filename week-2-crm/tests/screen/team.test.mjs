import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

function readTemplate(path) {
  return readFileSync(fileURLToPath(new URL(`../../templates/${path}`, import.meta.url)), "utf8");
}

describe("team page screen (US5.1)", () => {
  const team = readTemplate("team/team.html");

  it("shows the Overdue and Done-this-week labels for each salesperson row (AC5.1.1)", () => {
    expect(team).toContain('data-testid="team-row"');
    expect(team).toContain("Overdue follow-ups:");
    expect(team).toContain("Done this week:");
  });

  it("shows the window dates in Dhaka time (AC5.2.1)", () => {
    expect(team).toContain('data-testid="team-week-window"');
    expect(team).toContain("(Dhaka time)");
  });

  it("shows plain text when the team list is empty (AC5.1.2)", () => {
    expect(team).toContain('data-testid="team-empty"');
    expect(team).toContain("No salespeople yet.");
  });

  it("has the section heading for the salesperson list", () => {
    expect(team).toContain('id="team-heading"');
    expect(team).toContain("Salespeople");
  });
});
