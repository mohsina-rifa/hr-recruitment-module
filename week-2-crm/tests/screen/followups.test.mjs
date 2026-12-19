import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { describe, expect, it, vi } from "vitest";
import {
  CHECK_FIELDS_MESSAGE,
  GENERIC_ERROR_MESSAGE,
  createFollowUpActionController,
  createFollowUpPlanController,
} from "../../static/js/crm-screen.js";

function readTemplate(path) {
  return readFileSync(fileURLToPath(new URL(`../../templates/${path}`, import.meta.url)), "utf8");
}

function jsonResponse(status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function validation(fields) {
  return jsonResponse(422, {
    error: { code: "validation_error", message: "Some fields are not valid.", fields },
  });
}

function filledPlanController(overrides = {}) {
  const fetchImpl = overrides.fetchImpl ?? vi.fn(async () => jsonResponse(201, { id: 9 }));
  const onPlanned = overrides.onPlanned ?? vi.fn();
  const controller = createFollowUpPlanController({
    fetchImpl,
    csrfToken: "tok",
    leadId: "4",
    onPlanned,
  });
  Object.assign(controller, {
    kind: "CALL",
    scheduled_date: "2030-01-15",
    start_time: "10:00",
    note: "Call back about the sample",
  });
  return { controller, fetchImpl, onPlanned };
}

describe("follow-up plan form", () => {
  it("the plan form names the bad field from a 422", async () => {
    const { controller, onPlanned } = filledPlanController({
      fetchImpl: vi.fn(async () => validation({ note: "Enter a note." })),
    });

    await controller.submit();

    expect(controller.fieldErrors).toEqual({ note: "Enter a note." });
    expect(controller.error).toBe(CHECK_FIELDS_MESSAGE);
    expect(controller.busy).toBe(false);
    expect(onPlanned).not.toHaveBeenCalled();
  });

  it("a past time from the server is shown beside the time field", async () => {
    const { controller } = filledPlanController({
      fetchImpl: vi.fn(async () => validation({ scheduled_at: "Choose a time later." })),
    });

    await controller.submit();

    expect(controller.timeError).toBe("Choose a time later.");
  });

  it("a 201 calls onPlanned and posts the lead's follow-up route with the CSRF token", async () => {
    const { controller, fetchImpl, onPlanned } = filledPlanController();

    await controller.submit();

    const [url, options] = fetchImpl.mock.calls[0];
    expect(url).toBe("/api/leads/4/follow-ups");
    expect(options.headers["X-CSRFToken"]).toBe("tok");
    expect(JSON.parse(options.body)).toEqual({
      kind: "CALL",
      scheduled_date: "2030-01-15",
      start_time: "10:00",
      note: "Call back about the sample",
    });
    expect(onPlanned).toHaveBeenCalledWith({ id: 9 });
  });

  it("a 409 clash shows the server's message, not a field error", async () => {
    const { controller } = filledPlanController({
      fetchImpl: vi.fn(async () =>
        jsonResponse(409, {
          error: { code: "conflict", message: "You already have a planned follow-up at this date and time." },
        }),
      ),
    });

    await controller.submit();

    expect(controller.error).toBe("You already have a planned follow-up at this date and time.");
    expect(controller.fieldErrors).toEqual({});
  });

  it("a network failure shows the generic message", async () => {
    const { controller } = filledPlanController({
      fetchImpl: vi.fn(async () => {
        throw new Error("offline");
      }),
    });

    await controller.submit();

    expect(controller.error).toBe(GENERIC_ERROR_MESSAGE);
  });

  it("the lead detail shows the plan form only to the owner", () => {
    const section = readTemplate("followups/section.html");
    const planIndex = section.indexOf('data-testid="follow-up-plan-form"');
    const guardIndex = section.lastIndexOf("{% if is_owner %}", planIndex);
    const endIndex = section.indexOf("{% endif %}", planIndex);
    expect(planIndex).toBeGreaterThan(-1);
    expect(guardIndex).toBeGreaterThan(-1);
    expect(endIndex).toBeGreaterThan(planIndex);
  });
});

describe("follow-up row actions", () => {
  function actionForm(action, id = "12") {
    return { currentTarget: { dataset: { followUpId: id, action } } };
  }

  it("Done sends the outcome to the done route and reloads on 200", async () => {
    const fetchImpl = vi.fn(async () => jsonResponse(200, { status: "DONE" }));
    const onChanged = vi.fn();
    const controller = createFollowUpActionController({ fetchImpl, csrfToken: "tok", onChanged });
    controller.outcome = "Agreed to a sample";

    await controller.submit(actionForm("done"));

    const [url, options] = fetchImpl.mock.calls[0];
    expect(url).toBe("/api/follow-ups/12/done");
    expect(JSON.parse(options.body)).toEqual({ outcome: "Agreed to a sample" });
    expect(onChanged).toHaveBeenCalled();
  });

  it("an empty reason on cancel names the reason field", async () => {
    const fetchImpl = vi.fn(async () => validation({ reason: "Enter a reason." }));
    const controller = createFollowUpActionController({ fetchImpl, csrfToken: "t", onChanged: vi.fn() });

    await controller.submit(actionForm("cancel"));

    expect(controller.fieldErrors).toEqual({ reason: "Enter a reason." });
    expect(fetchImpl.mock.calls[0][0]).toBe("/api/follow-ups/12/cancel");
  });

  it("reschedule sends the Dhaka date and time to the reschedule route", async () => {
    const fetchImpl = vi.fn(async () => jsonResponse(200, { status: "PLANNED" }));
    const controller = createFollowUpActionController({ fetchImpl, csrfToken: "t", onChanged: vi.fn() });
    controller.scheduled_date = "2030-02-01";
    controller.start_time = "14:15";

    await controller.submit(actionForm("reschedule"));

    const [url, options] = fetchImpl.mock.calls[0];
    expect(url).toBe("/api/follow-ups/12/reschedule");
    expect(JSON.parse(options.body)).toEqual({ scheduled_date: "2030-02-01", start_time: "14:15" });
  });

  it("a 409 on a locked follow-up shows the server message and does not reload", async () => {
    const fetchImpl = vi.fn(async () =>
      jsonResponse(409, { error: { code: "conflict", message: "This follow-up is locked." } }),
    );
    const onChanged = vi.fn();
    const controller = createFollowUpActionController({ fetchImpl, csrfToken: "t", onChanged });

    await controller.submit(actionForm("done"));

    expect(controller.error).toBe("This follow-up is locked.");
    expect(onChanged).not.toHaveBeenCalled();
  });
});
