import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { describe, expect, it, vi } from "vitest";
import { createFollowUpActionController } from "../../static/js/crm-screen.js";

function readTemplate(path) {
  return readFileSync(fileURLToPath(new URL(`../../templates/${path}`, import.meta.url)), "utf8");
}

function jsonResponse(status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

describe("worklist screen", () => {
  const worklist = readTemplate("followups/worklist.html");

  it("the three sections appear in order: Overdue, Today, Upcoming (AC4.1.1, AC4.2.1)", () => {
    // The template loops over the groups, so the order is the order the page builds them in.
    const pages = readFileSync(fileURLToPath(new URL("../../followups/pages.py", import.meta.url)), "utf8");
    const overdue = pages.indexOf('("overdue", "Overdue")');
    const today = pages.indexOf('("today", "Today")');
    const upcoming = pages.indexOf('("upcoming", "Upcoming")');
    expect(overdue).toBeGreaterThan(-1);
    expect(today).toBeGreaterThan(overdue);
    expect(upcoming).toBeGreaterThan(today);
    expect(worklist).toContain('data-testid="worklist-{{ group.key }}"');
  });

  it("an empty group shows the plain text message in each section (AC4.1.4, BR4.12)", () => {
    expect(worklist).toContain('data-testid="worklist-{{ group.key }}-empty"');
    expect(worklist).toContain("No follow-ups in this group.");
  });

  it("each row offers Done, Cancel and Reschedule (AC4.1.5)", () => {
    expect(worklist).toContain('data-testid="follow-up-done"');
    expect(worklist).toContain('data-testid="follow-up-cancel"');
    expect(worklist).toContain('data-testid="follow-up-reschedule"');
  });

  it("every shown time is labelled Dhaka time (AC4.3.2)", () => {
    expect(worklist).toContain("Dhaka time");
    expect(worklist).toContain("New start time (Dhaka)");
  });

  it("the page names the Dhaka date it judged the groups on (BR4.3)", () => {
    expect(worklist).toContain("{{ dhaka_today }}");
  });

  it("a manager has no worklist link: the link sits in the salesperson branch only", () => {
    const header = readTemplate("partials/header.html");
    const managerBranch = header.indexOf("{% if user.is_manager %}");
    const elseBranch = header.indexOf("{% else %}", managerBranch);
    const endBranch = header.indexOf("{% endif %}", elseBranch);
    const link = header.indexOf('data-testid="nav-worklist"');
    expect(link).toBeGreaterThan(elseBranch);
    expect(link).toBeLessThan(endBranch);
  });
});

describe("worklist row actions reuse the U3 controller", () => {
  it("Done on a worklist row posts to the U3 done route (AC4.1.5)", async () => {
    const fetchImpl = vi.fn(async () => jsonResponse(200, { id: 5, status: "DONE" }));
    const onChanged = vi.fn();
    const controller = createFollowUpActionController({
      fetchImpl,
      csrfToken: "tok",
      onChanged,
    });
    controller.outcome = "Agreed a sample";
    await controller.submit({
      currentTarget: { dataset: { followUpId: "5", action: "done" } },
    });
    expect(fetchImpl).toHaveBeenCalledWith(
      "/api/follow-ups/5/done",
      expect.objectContaining({ method: "POST" }),
    );
    expect(onChanged).toHaveBeenCalled();
  });

  it("a reschedule refused with 422 names scheduled_at beside the time field (BR4.9)", async () => {
    const fetchImpl = vi.fn(async () =>
      jsonResponse(422, {
        error: {
          code: "validation_error",
          message: "Some fields are not valid.",
          fields: { scheduled_at: "Choose a time later than the current Dhaka time." },
        },
      }),
    );
    const controller = createFollowUpActionController({
      fetchImpl,
      csrfToken: "tok",
      onChanged: vi.fn(),
    });
    controller.scheduled_date = "2020-01-01";
    controller.start_time = "10:00";
    await controller.submit({
      currentTarget: { dataset: { followUpId: "5", action: "reschedule" } },
    });
    expect(controller.timeError).toBe("Choose a time later than the current Dhaka time.");
  });
});
