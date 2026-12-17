import { describe, expect, it, vi } from "vitest";
import {
  EMPTY_FORM,
  buildJobPayload,
  buildReopenPayload,
  canClose,
  canPublish,
  canReopen,
  errorSummary,
  findJob,
  jobToForm,
  jobsPanel,
} from "../../app/static/js/jobs-panel.js";

const DRAFT = {
  id: 3,
  title: "Data Analyst",
  description: "Monthly reports.",
  department: "Analytics",
  location: "Dhaka",
  employment_type: "contract",
  salary_min: 50000,
  salary_max: 70000,
  openings: 1,
  deadline: "2026-12-31",
  status: "draft",
};
const PUBLISHED = { ...DRAFT, id: 4, status: "published" };

function okResult(data = {}) {
  return { ok: true, status: 200, data, fields: {}, message: "" };
}

function refused(status, fields, message = "Some fields are invalid.") {
  return { ok: false, status, data: {}, fields, message };
}

function clickOn(jobId) {
  return { currentTarget: { dataset: { jobId: String(jobId) } } };
}

function makePanel(jobs = [DRAFT, PUBLISHED], result = okResult()) {
  const api = { post: vi.fn().mockResolvedValue(result), patch: vi.fn().mockResolvedValue(result) };
  const reload = vi.fn();
  return { panel: jobsPanel(api, jobs, reload), api, reload };
}

describe("empty state (AC1.4.16)", () => {
  it("starts with the form closed and a blank create form when no jobs exist", () => {
    const { panel } = makePanel([]);

    expect(panel.jobs).toEqual([]);
    expect(panel.formOpen).toBe(false);

    panel.startCreate();

    expect(panel.formOpen).toBe(true);
    expect(panel.formTitle).toBe("Create job");
    expect(panel.form).toEqual({ ...EMPTY_FORM });
  });
});

describe("validation message rendering (AC1.4.2-AC1.4.6)", () => {
  it("shows each field's messages next to that field and keeps the answers", async () => {
    const { panel, reload } = makePanel(
      [],
      refused(422, { openings: ["Ensure this value is greater than or equal to 1."] }),
    );
    panel.startCreate();
    panel.form.title = "Kept title";
    panel.form.openings = "0";

    await panel.save();

    expect(panel.errors).toEqual({ openings: "Ensure this value is greater than or equal to 1." });
    expect(panel.message).toBe("Some fields are invalid.");
    expect(panel.form.title).toBe("Kept title");
    expect(reload).not.toHaveBeenCalled();
  });

  it("joins several messages for one field into one line", async () => {
    const { panel } = makePanel([], refused(422, { title: ["Too long.", "Not allowed."] }));
    panel.startCreate();

    await panel.save();

    expect(panel.errors.title).toBe("Too long. Not allowed.");
  });

  it("clears old messages when the form is opened again", async () => {
    const { panel } = makePanel([], refused(422, { title: ["Too long."] }));
    panel.startCreate();
    await panel.save();

    panel.cancel();
    panel.startCreate();

    expect(panel.errors).toEqual({});
    expect(panel.message).toBe("");
  });
});

describe("publish button state (AC1.5.1, AC1.5.4)", () => {
  it("allows publishing only a draft", () => {
    expect(canPublish(DRAFT)).toBe(true);
    expect(canPublish(PUBLISHED)).toBe(false);
    expect(canPublish({ ...DRAFT, status: "closed" })).toBe(false);
  });

  it("publishes a draft through the API and reloads the panel", async () => {
    const { panel, api, reload } = makePanel();

    await panel.publish(clickOn(3));

    expect(api.post).toHaveBeenCalledWith("/api/v1/jobs/3/publish");
    expect(reload).toHaveBeenCalledOnce();
    expect(panel.sending).toBe(false);
  });

  it("never sends a publish for a job that is not a draft", async () => {
    const { panel, api } = makePanel();

    await panel.publish(clickOn(4));

    expect(api.post).not.toHaveBeenCalled();
    expect(panel.message).toBe("Only a draft job can be published.");
  });

  it("explains a refused publish with the field message", async () => {
    const { panel, reload } = makePanel(
      [DRAFT],
      refused(422, { deadline: ["The deadline has passed. Choose today or a later date."] }),
    );

    await panel.publish(clickOn(3));

    expect(panel.message).toBe("The deadline has passed. Choose today or a later date.");
    expect(reload).not.toHaveBeenCalled();
  });
});

describe("create and edit", () => {
  it("creates with a POST and edits with a PATCH of the same fields", async () => {
    const { panel, api, reload } = makePanel();
    panel.startCreate();
    Object.assign(panel.form, { title: " New ", salary_min: "100", salary_max: "200" });

    await panel.save();

    expect(api.post).toHaveBeenCalledWith(
      "/api/v1/jobs",
      expect.objectContaining({ title: "New", salary_min: 100, salary_max: 200, openings: 1 }),
    );

    panel.startEdit(clickOn(3));
    expect(panel.formTitle).toBe("Edit job");
    expect(panel.form.title).toBe("Data Analyst");

    await panel.save();

    expect(api.patch).toHaveBeenCalledWith("/api/v1/jobs/3", buildJobPayload(jobToForm(DRAFT)));
    expect(reload).toHaveBeenCalledTimes(2);
  });

  it("tells the recruiter to reload when the job to edit is no longer listed", () => {
    const { panel } = makePanel();

    panel.startEdit(clickOn(99));

    expect(panel.formOpen).toBe(false);
    expect(panel.message).toMatch(/Reload/);
  });
});

const CLOSED = { ...DRAFT, id: 5, status: "closed", can_reopen: true };
const PAST_DEADLINE = { ...DRAFT, id: 6, status: "published", can_reopen: true };

describe("close now (BR5.1)", () => {
  it("allows closing only a published job", () => {
    expect(canClose(PUBLISHED)).toBe(true);
    expect(canClose(DRAFT)).toBe(false);
    expect(canClose(CLOSED)).toBe(false);
  });

  it("asks first, then closes the job through the API and reloads", async () => {
    const { panel, api, reload } = makePanel([PUBLISHED]);

    panel.startClose(clickOn(4));

    expect(panel.closeOpen).toBe(true);
    expect(panel.closePrompt).toBe('Close "Data Analyst" now? Job seekers can no longer apply.');
    expect(api.post).not.toHaveBeenCalled();

    await panel.confirmClose();

    expect(api.post).toHaveBeenCalledWith("/api/v1/jobs/4/close");
    expect(reload).toHaveBeenCalledOnce();
    expect(panel.closeOpen).toBe(false);
  });

  it("keeps the job open when the recruiter changes their mind", () => {
    const { panel, api } = makePanel([PUBLISHED]);

    panel.startClose(clickOn(4));
    panel.cancelClose();

    expect(panel.closeOpen).toBe(false);
    expect(panel.closePrompt).toBe("");
    expect(api.post).not.toHaveBeenCalled();
  });

  it("shows a 409 refusal as a message", async () => {
    const { panel, reload } = makePanel(
      [PUBLISHED],
      refused(409, {}, "Only a published job can be closed."),
    );
    panel.startClose(clickOn(4));

    await panel.confirmClose();

    expect(panel.message).toBe("Only a published job can be closed.");
    expect(reload).not.toHaveBeenCalled();
  });

  it("never asks to close a job that is not published", () => {
    const { panel } = makePanel([DRAFT]);

    panel.startClose(clickOn(3));

    expect(panel.closeOpen).toBe(false);
    expect(panel.message).toBe("Only a published job can be closed.");
  });
});

describe("reopen (US2.5)", () => {
  it("offers reopen only for a job the server marked as no longer open", () => {
    expect(canReopen(CLOSED)).toBe(true);
    expect(canReopen(PAST_DEADLINE)).toBe(true);
    expect(canReopen(PUBLISHED)).toBe(false);
    expect(canReopen(DRAFT)).toBe(false);
  });

  it("sends the new deadline, and openings only when given (AC2.5.1)", async () => {
    const { panel, api, reload } = makePanel([CLOSED, PAST_DEADLINE]);

    panel.startReopen(clickOn(5));
    expect(panel.reopenOpen).toBe(true);
    expect(panel.reopenTitle).toBe('Reopen "Data Analyst"');
    panel.reopenForm.deadline = " 2026-06-20 ";
    await panel.saveReopen();

    expect(api.post).toHaveBeenCalledWith("/api/v1/jobs/5/reopen", { deadline: "2026-06-20" });
    expect(reload).toHaveBeenCalledOnce();

    panel.startReopen(clickOn(6));
    Object.assign(panel.reopenForm, { deadline: "2026-06-20", openings: "3" });
    await panel.saveReopen();

    expect(api.post).toHaveBeenLastCalledWith("/api/v1/jobs/6/reopen", {
      deadline: "2026-06-20",
      openings: 3,
    });
  });

  it("shows a 422 message beside the deadline and keeps the form open (AC2.5.2)", async () => {
    const { panel, reload } = makePanel(
      [CLOSED],
      refused(422, { deadline: ["The new deadline has passed. Choose today or a later date."] }),
    );
    panel.startReopen(clickOn(5));
    panel.reopenForm.deadline = "2026-06-13";

    await panel.saveReopen();

    expect(panel.reopenErrors).toEqual({
      deadline: "The new deadline has passed. Choose today or a later date.",
    });
    expect(panel.reopenOpen).toBe(true);
    expect(panel.message).toBe("Some fields are invalid.");
    expect(reload).not.toHaveBeenCalled();
  });

  it("shows a 422 message beside openings when the job is full (AC2.5.3)", async () => {
    const { panel } = makePanel(
      [CLOSED],
      refused(422, { openings: ["Openings must be more than the 1 already hired."] }),
    );
    panel.startReopen(clickOn(5));

    await panel.saveReopen();

    expect(panel.reopenErrors.openings).toBe("Openings must be more than the 1 already hired.");
  });

  it("shows a 409 refusal as a message", async () => {
    const { panel } = makePanel(
      [CLOSED],
      refused(409, {}, "Only a closed job, or one past its deadline or full, can be reopened."),
    );
    panel.startReopen(clickOn(5));

    await panel.saveReopen();

    expect(panel.message).toBe(
      "Only a closed job, or one past its deadline or full, can be reopened.",
    );
  });

  it("clears the form and its messages when cancelled or opened again", async () => {
    const { panel } = makePanel([CLOSED], refused(422, { deadline: ["Choose the new deadline."] }));
    panel.startReopen(clickOn(5));
    await panel.saveReopen();

    panel.cancelReopen();
    expect(panel.reopenOpen).toBe(false);
    expect(panel.reopenErrors).toEqual({});

    panel.startReopen(clickOn(5));
    expect(panel.reopenForm).toEqual({ deadline: "", openings: "" });
  });

  it("refuses to open the form for a job that is still open", () => {
    const { panel } = makePanel([PUBLISHED]);

    panel.startReopen(clickOn(4));

    expect(panel.reopenOpen).toBe(false);
    expect(panel.message).toMatch(/no longer takes applications/);
  });

  it("sends openings typed as text unchanged so the server names the field", () => {
    expect(buildReopenPayload({ deadline: "2026-06-20", openings: "two" })).toEqual({
      deadline: "2026-06-20",
      openings: "two",
    });
    expect(buildReopenPayload({})).toEqual({ deadline: "" });
  });
});

describe("helpers", () => {
  it("sends whole numbers as numbers and anything else as typed", () => {
    const payload = buildJobPayload({ ...EMPTY_FORM, salary_min: "1.5", openings: " 3 " });

    expect(payload.salary_min).toBe("1.5");
    expect(payload.openings).toBe(3);
    expect(payload.salary_max).toBe("");
  });

  it("finds a job by id whether the id is a number or text", () => {
    expect(findJob([DRAFT], "3")).toBe(DRAFT);
    expect(findJob([DRAFT], 5)).toBeUndefined();
  });

  it("summarises a refusal with its message when no field is named", () => {
    expect(errorSummary(refused(409, {}, "Only a draft job can be published."))).toBe(
      "Only a draft job can be published.",
    );
  });
});
