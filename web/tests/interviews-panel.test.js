import { describe, expect, it, vi } from "vitest";
import {
  CANCEL_ERROR,
  FILTER_NAMES,
  LOAD_ERROR,
  NOTHING_CHANGED,
  REASON_TOO_LONG,
  changedFields,
  interviewsPanel,
  pageLink,
  pageText,
  readQuery,
  reasonProblem,
  toInterview,
} from "../../app/static/js/interviews-panel.js";
import {
  CHOOSE_INTERVIEWER,
  ENTER_END,
  INTERVIEWERS_ERROR,
  SAVE_ERROR,
  dhakaInstant,
  dhakaParts,
  slotBody,
  slotText,
} from "../../app/static/js/interview-slot.js";
import {
  AT_END,
  BEFORE_END,
  INTERVIEW,
  answer,
  clickOn,
  deferred,
  fakeApi,
  fakeLink,
  page,
  refusal,
} from "./interview-fixtures.js";

function makePanel({ search = "", clock = () => BEFORE_END, ...answers } = {}) {
  const api = fakeApi(answers);
  const link = fakeLink(search);
  const initial = { rows: [INTERVIEW], paging: { count: 1, page: 1, page_size: 20 } };
  return { panel: interviewsPanel(api, initial, link, clock), api, link };
}

describe("Dhaka times and the +06:00 offset (BR1.5, BR6.3)", () => {
  it("shows a booking in Dhaka time and names the end day only when it differs", () => {
    expect(slotText(INTERVIEW.starts_at, INTERVIEW.ends_at)).toBe(
      "15 Jun 2026, 10:00 to 11:00 (Dhaka time)",
    );
    expect(slotText("2026-06-18T17:00:00Z", "2026-06-18T18:30:00Z")).toBe(
      "18 Jun 2026, 23:00 to 19 Jun 2026, 00:30 (Dhaka time)",
    );
  });

  it("builds the instant from the Dhaka date and time inputs with +06:00", () => {
    expect(dhakaInstant("2026-06-15", "10:00")).toBe("2026-06-15T10:00:00+06:00");
    expect(new Date(dhakaInstant("2026-06-15", "10:00")).getTime()).toBe(
      new Date(INTERVIEW.starts_at).getTime(),
    );
    expect(dhakaInstant("", "10:00")).toBe("");
  });

  it("reads a UTC instant back as Dhaka inputs, across midnight UTC", () => {
    expect(dhakaParts("2026-06-18T18:00:00Z")).toEqual({ date: "2026-06-19", time: "00:00" });
  });

  it("sends the interviewer as a number and both times with the offset", () => {
    const slot = { interviewer: "2", startDate: "2026-06-15", startTime: "10:00", endDate: "2026-06-15", endTime: "11:00" };
    expect(slotBody(slot)).toEqual({
      interviewer: 2,
      starts_at: "2026-06-15T10:00:00+06:00",
      ends_at: "2026-06-15T11:00:00+06:00",
    });
  });
});

describe("rows and filters in the link (AC5.4.11)", () => {
  it("labels a row and offers Complete only once the interview has ended", () => {
    const before = toInterview(INTERVIEW, BEFORE_END);
    expect([before.status_label, before.is_scheduled, before.can_complete]).toEqual(["Scheduled", true, false]);
    expect(toInterview(INTERVIEW, AT_END).can_complete).toBe(true);
    expect(toInterview({ ...INTERVIEW, status: "cancelled" }, AT_END).can_complete).toBe(false);
  });

  it("reads the filters from the link, every one empty by default", () => {
    expect(readQuery("?status=scheduled&interviewer=2", FILTER_NAMES)).toEqual({
      status: "scheduled",
      interviewer: "2",
      page: "",
      page_size: "",
    });
  });

  it("writes the filters to the link and fetches that page when they are applied", async () => {
    const { panel, api, link } = makePanel({ search: "?page=3" });

    panel.filters.status = "completed";
    await panel.applyFilters();

    expect(link.write).toHaveBeenCalledWith("?status=completed");
    expect(api.get).toHaveBeenCalledWith("/api/v1/interviews?status=completed");
    expect(panel.filters.page).toBe("1");
  });

  it("keeps the filters in the page links and offers only the pages that exist", () => {
    const paging = { count: 45, page: 2, page_size: 20 };
    const filters = { status: "scheduled", interviewer: "", page: "2", page_size: "" };

    expect(pageLink(filters, paging, FILTER_NAMES, -1)).toBe("?status=scheduled&page=1");
    expect(pageLink(filters, paging, FILTER_NAMES, 1)).toBe("?status=scheduled&page=3");
    expect(pageLink(filters, { ...paging, page: 3 }, FILTER_NAMES, 1)).toBe("");
    expect(pageText({ count: 1, page: 1 })).toBe("Page 1, 1 interview");
    expect(pageText({ count: 45, page: 2 })).toBe("Page 2, 45 interviews");
  });

  it("moves to the next and previous pages", async () => {
    const { panel, api } = makePanel({ list: answer(page([INTERVIEW], { count: 45, page: 2 })) });
    panel.paging = { count: 45, page: 1, page_size: 20 };

    await panel.nextPage();
    expect(api.get).toHaveBeenLastCalledWith("/api/v1/interviews?page=2");
    await panel.previousPage();
    expect(api.get).toHaveBeenLastCalledWith("/api/v1/interviews?page=1");
  });
});

describe("loading, empty and error states (AC5.4.12, AC5.4.13)", () => {
  it("shows the loading state while the list is fetched", async () => {
    const held = deferred();
    const { panel, api } = makePanel();
    api.get.mockReturnValueOnce(held.promise);

    const loading = panel.load();
    expect(panel.loading).toBe(true);
    held.release(answer(page([])));
    await loading;

    expect(panel.loading).toBe(false);
    expect(panel.isEmpty).toBe(true);
    expect(panel.hasRows).toBe(false);
  });

  it("names a bad filter on 422 and shows the interviews error, never a blank panel, on 500", async () => {
    const { panel, api } = makePanel({ list: refusal(422, { status: ["Choose a valid status."] }) });
    await panel.load();
    expect(panel.loadError).toBe("Choose a valid status.");

    api.get.mockResolvedValueOnce(refusal(500));
    await panel.applyFilters();
    expect([panel.loadError, panel.isEmpty, panel.rows]).toEqual([LOAD_ERROR, false, []]);
  });
});

describe("the Reschedule dialog (AC5.4.1, AC5.4.3, AC5.4.5)", () => {
  it("opens with the booking as Dhaka inputs and loads the interviewers", async () => {
    const { panel, api } = makePanel();

    await panel.openReschedule(clickOn(INTERVIEW.id));

    expect(panel.rescheduleTitle).toBe("Reschedule the interview with নুসরাত জাহান");
    expect(panel.slot).toMatchObject({ interviewer: "2", startDate: "2026-06-15", startTime: "10:00", endTime: "11:00" });
    expect(api.get).toHaveBeenCalledWith("/api/v1/users?role=interviewer");
    expect(panel.slot.interviewers.map((person) => person.value)).toEqual(["2", "4"]);
  });

  it("says so when the interviewers cannot be loaded", async () => {
    const { panel } = makePanel({ users: refusal(500) });

    await panel.openReschedule(clickOn(INTERVIEW.id));

    expect(panel.slot.message).toBe(INTERVIEWERS_ERROR);
  });

  it("does not open for a row that is not Scheduled", async () => {
    const { panel } = makePanel();
    panel.rows = [toInterview({ ...INTERVIEW, status: "completed" }, AT_END)];

    await panel.openReschedule(clickOn(INTERVIEW.id));
    panel.openCancel(clickOn(INTERVIEW.id));

    expect(panel.rescheduleRow).toBe(null);
    expect(panel.cancel.row).toBe(null);
  });

  it("sends only what changed and shows the new time on 200", async () => {
    const moved = { ...INTERVIEW, starts_at: "2026-06-15T08:00:00Z", ends_at: "2026-06-15T09:00:00Z" };
    const { panel, api } = makePanel({ patch: answer(moved) });
    await panel.openReschedule(clickOn(INTERVIEW.id));
    Object.assign(panel.slot, { startTime: "14:00", endTime: "15:00" });

    await panel.sendReschedule();

    expect(api.patch).toHaveBeenCalledWith("/api/v1/interviews/5", {
      starts_at: "2026-06-15T14:00:00+06:00",
      ends_at: "2026-06-15T15:00:00+06:00",
    });
    expect(panel.rows[0].slot_text).toBe("15 Jun 2026, 14:00 to 15:00 (Dhaka time)");
    expect(panel.notice).toContain("14:00 to 15:00");
    expect(panel.rescheduleRow).toBe(null);
  });

  it("sends nothing when nothing changed", async () => {
    const { panel, api } = makePanel();
    await panel.openReschedule(clickOn(INTERVIEW.id));

    await panel.sendReschedule();

    expect(api.patch).not.toHaveBeenCalled();
    expect(panel.slot.message).toBe(NOTHING_CHANGED);
  });

  it("keeps the dialog open with the clash message on 409", async () => {
    const { panel } = makePanel({ patch: refusal(409, {}, "The interviewer is busy at that time.") });
    await panel.openReschedule(clickOn(INTERVIEW.id));
    panel.slot.startTime = "10:30";
    panel.slot.endTime = "11:30";

    await panel.sendReschedule();

    expect(panel.slot.message).toBe("The interviewer is busy at that time.");
    expect(panel.rescheduleRow).not.toBe(null);
  });

  it("shows a field message beside its field on 422", async () => {
    const weekend = "Interviews cannot be on a Friday or Saturday (Dhaka time).";
    const { panel } = makePanel({ patch: refusal(422, { starts_at: [weekend] }, "Some fields are invalid.") });
    await panel.openReschedule(clickOn(INTERVIEW.id));
    panel.slot.startDate = "2026-06-19";
    panel.slot.endDate = "2026-06-19";

    await panel.sendReschedule();

    expect(panel.slot.fieldErrors.starts_at).toBe(weekend);
    expect(panel.slot.message).toBe("");
  });

  it("shows a plain error on 500 and checks the inputs before sending", async () => {
    const { panel, api } = makePanel({ patch: refusal(500) });
    await panel.openReschedule(clickOn(INTERVIEW.id));
    panel.slot.endTime = "";
    await panel.sendReschedule();
    expect(panel.slot.fieldErrors.ends_at).toBe(ENTER_END);
    expect(api.patch).not.toHaveBeenCalled();

    panel.slot.endTime = "12:00";
    await panel.sendReschedule();
    expect(panel.slot.message).toBe(SAVE_ERROR);
  });

  it("stops Escape while sending and returns focus when it closes", async () => {
    const { panel } = makePanel();
    const event = clickOn(INTERVIEW.id);
    await panel.openReschedule(event);
    const escape = { preventDefault: vi.fn() };

    panel.slot.sending = true;
    panel.keepWhileSending(escape);
    expect(escape.preventDefault).toHaveBeenCalled();

    panel.closeReschedule();
    expect(event.currentTarget.focus).toHaveBeenCalled();
    expect(panel.slot.sending).toBe(false);
  });
});

describe("the Cancel dialog (AC5.4.7, AC5.4.8)", () => {
  it("cancels with a Bangla reason and shows the row as Cancelled on 200", async () => {
    const reason = "প্রার্থী সময় বদলাতে বলেছেন।";
    const { panel, api } = makePanel({ post: answer({ ...INTERVIEW, status: "cancelled", cancel_reason: reason }) });
    panel.openCancel(clickOn(INTERVIEW.id));
    panel.cancel.reason = reason;

    expect(panel.cancelTitle).toBe("Cancel the interview with নুসরাত জাহান");
    await panel.sendCancel();

    expect(api.post).toHaveBeenCalledWith("/api/v1/interviews/5/cancel", { reason });
    expect(panel.rows[0]).toMatchObject({ status_label: "Cancelled", is_scheduled: false });
    expect(panel.cancel.row).toBe(null);
  });

  it("refuses a reason over 500 characters before sending", async () => {
    const { panel, api } = makePanel();
    panel.openCancel(clickOn(INTERVIEW.id));
    panel.cancel.reason = "a".repeat(501);

    await panel.sendCancel();

    expect(reasonProblem("a".repeat(500))).toBe("");
    expect(panel.cancel.fieldErrors.reason).toBe(REASON_TOO_LONG);
    expect(api.post).not.toHaveBeenCalled();
  });

  it("keeps the dialog open with the message on 409 and a plain error on 500", async () => {
    const { panel, api } = makePanel({ post: refusal(409, {}, "Only a Scheduled interview can be changed.") });
    panel.openCancel(clickOn(INTERVIEW.id));
    await panel.sendCancel();
    expect(panel.cancel.message).toBe("Only a Scheduled interview can be changed.");

    api.post.mockResolvedValueOnce(refusal(500));
    await panel.sendCancel();
    expect(panel.cancel.message).toBe(CANCEL_ERROR);
    expect(panel.cancelLabel).toBe("Cancel interview");
  });

  it("finds the changed fields only", () => {
    const body = { interviewer: 4, starts_at: "2026-06-15T10:00:00+06:00", ends_at: "2026-06-15T12:00:00+06:00" };
    expect(changedFields(body, INTERVIEW)).toEqual({ interviewer: 4, ends_at: body.ends_at });
  });

  it("asks for an interviewer before sending when none is chosen", async () => {
    const { panel, api } = makePanel();
    await panel.openReschedule(clickOn(INTERVIEW.id));
    panel.slot.interviewer = "";

    await panel.sendReschedule();

    expect(panel.slot.fieldErrors.interviewer).toBe(CHOOSE_INTERVIEWER);
    expect(api.patch).not.toHaveBeenCalled();
  });
});
