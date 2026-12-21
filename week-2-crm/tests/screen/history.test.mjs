import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { describe, expect, it } from "vitest";

function readTemplate(path) {
  return readFileSync(fileURLToPath(new URL(`../../templates/${path}`, import.meta.url)), "utf8");
}

describe("history screen (US5.3)", () => {
  const history = readTemplate("history/history.html");

  it("shows each entry with its actor and the Dhaka time label (AC5.3.1, AC5.3.2, AC4.3.5)", () => {
    expect(history).toContain('data-testid="history-entry"');
    expect(history).toContain('data-testid="history-actor"');
    expect(history).toContain('data-testid="history-time"');
    expect(history).toContain("{{ entry.occurred_dhaka }}");
  });

  it("shows the facts of each entry as labelled lines (AC5.3.2 to AC5.3.4)", () => {
    expect(history).toContain('data-testid="history-fact"');
    expect(history).toContain("{{ key }}: {{ value }}");
  });

  it("shows plain text when there is no history (edge case: a new lead with no events)", () => {
    expect(history).toContain('data-testid="history-empty"');
    expect(history).toContain("No history yet.");
  });

  it("has no edit or delete control on any entry (AC5.4.1, AC5.4.2)", () => {
    expect(history).not.toMatch(/<form|<button|method="(put|patch|delete)"/i);
  });
});
