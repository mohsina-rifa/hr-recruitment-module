import { describe, expect, it, vi } from "vitest";
import {
  CHOOSE_MOVE,
  HISTORY_ERROR,
  LOAD_ERROR,
  MOVE_ERROR,
  REASON_REQUIRED,
  REASON_TOO_LONG,
  applicantsPanel,
  clientProblem,
  dhakaDay,
  dhakaTime,
  filterQuery,
  moveLabel,
  readFilters,
  toEntry,
  toRow,
} from "../../app/static/js/applicants-panel.js";
import { SAVE_ERROR } from "../../app/static/js/interview-slot.js";
import { INTERVIEW, INTERVIEWERS as STAFF } from "./interview-fixtures.js";

const INTERVIEWERS = { results: STAFF.results.slice(0, 1) };
const BOOKED = { ...INTERVIEW };

const SCREENING_MOVES = [
  { to_step: "interview", kind: "forward", reason_required: false },
  { to_step: "applied", kind: "back", reason_required: true },
  { to_step: "rejected", kind: "reject", reason_required: false },
  { to_step: "withdrawn", kind: "withdraw", reason_required: true },
];
const ROW = {
  id: 7,
  full_name: "নুসরাত জাহান",
  job: { id: 3, title: "Backend Developer" },
  step: "screening",
  rejected_from: "",
  created_at: "2026-06-14T20:00:00Z",
  version: 2,
  allowed_moves: SCREENING_MOVES,
};
const COUNTS = { applied: 0, screening: 1, interview: 0, offer: 0, hired: 0, rejected: 0, withdrawn: 0 };
const PAGE = { count: 1, page: 1, page_size: 20, results: [ROW], counts: COUNTS, total: 1 };

function ok(data) {
  return { ok: true, status: 200, data, fields: {}, message: "" };
}

function failed(status, data = {}, fields = {}, message = "Refused.") {
  return { ok: false, status, data, fields, message };
}

function makePanel({ get = ok(PAGE), post = ok(ROW), search = "" } = {}) {
  const api = {
    get: vi.fn().mockResolvedValue(get),
    post: vi.fn().mockResolvedValue(post),
  };
  const link = { read: () => search, write: vi.fn() };
  const initial = { rows: [ROW], counts: COUNTS, total: 1, paging: { count: 1, page: 1, page_size: 20 } };
  return { panel: applicantsPanel(api, initial, link), api, link };
}

function clickOn(id) {
  return { currentTarget: { dataset: { id: String(id) }, focus: vi.fn() } };
}

function openDialog(panel, choice = "") {
  panel.openMove(clickOn(ROW.id));
  panel.dialog.choice = choice;
}

describe("labels and Dhaka times (BR3.2)", () => {
  it("shows a UTC instant as its Dhaka day and time", () => {
    expect(dhakaDay("2026-06-14T20:00:00Z")).toBe("15 Jun 2026");
    expect(dhakaTime("2026-06-14T04:00:00Z")).toBe("14 Jun 2026, 10:00 (Dhaka time)");
  });

  it("names every kind of move in words", () => {
    expect(SCREENING_MOVES.map(moveLabel)).toEqual([
      "Forward to Interview",
      "Back to Applied",
      "Reject",
      "Withdraw",
    ]);
    expect(moveLabel({ to_step: "screening", kind: "undo_reject" })).toBe(
      "Undo rejection (back to Screening)",
    );
  });

  it("prepares rows and history entries for x-text", () => {
    const row = toRow({ ...ROW, step: "hired", allowed_moves: [] });
    expect([row.step_label, row.applied_text, row.has_moves]).toEqual(["Hired", "15 Jun 2026", false]);

    const entry = toEntry({
      id: 1,
      actor: { id: 1, name: "Tanvir Ahmed" },
      from_step: "applied",
      to_step: "withdrawn",
      reason: "Took another job.",
      created_at: "2026-06-14T04:00:00Z",
    });
    expect(entry.move_text).toBe("Applied → Withdrawn");
    expect(entry.when_text).toBe("14 Jun 2026, 10:00 (Dhaka time), by Tanvir Ahmed");
  });
});

describe("filters in the link (AC4.1.3, AC4.1.9)", () => {
  it("reads the filters from the link with newest as the default sort", () => {
    expect(readFilters("?job=3&step=screening&page=2")).toEqual({
      job: "3",
      step: "screening",
      sort: "newest",
      page: "2",
      page_size: "",
    });
  });

  it("writes only the filters that are set", () => {
    expect(filterQuery({ job: "3", step: "", sort: "oldest", page: "" })).toBe("?job=3&sort=oldest");
    expect(filterQuery({})).toBe("");
  });

  it("updates the link and fetches the list when a filter is applied", async () => {
    const { panel, api, link } = makePanel({ search: "?page=4" });
    panel.filters.step = "screening";

    await panel.applyFilters();

    expect(link.write).toHaveBeenCalledWith("?step=screening&sort=newest");
    expect(api.get).toHaveBeenCalledWith("/api/v1/applications?step=screening&sort=newest");
    expect(panel.rows).toHaveLength(1);
  });

  it("keeps the filters in the next and previous page links", async () => {
    const twoPages = { ...PAGE, count: 50, page: 2 };
    const { panel, api } = makePanel({ get: ok(twoPages), search: "?job=3" });

    await panel.nextPage();

    expect(api.get).toHaveBeenCalledWith("/api/v1/applications?job=3&sort=newest&page=2");
    expect(panel.previousUrl).toBe("?job=3&sort=newest&page=1");
    expect(panel.nextUrl).toBe("?job=3&sort=newest&page=3");
    expect(panel.pageText).toBe("Page 2, 50 applicants");
    await panel.previousPage();
    expect(api.get).toHaveBeenLastCalledWith("/api/v1/applications?job=3&sort=newest&page=1");
  });
});

describe("loading, empty and error states (AC4.1.7, AC4.1.12, AC4.1.13)", () => {
  it("shows the loading state while the list is fetched", async () => {
    const { panel, api } = makePanel();
    let finish;
    api.get.mockReturnValue(new Promise((resolve) => (finish = resolve)));

    const loading = panel.load();

    expect(panel.loading).toBe(true);
    expect(panel.isEmpty).toBe(false);
    finish(ok(PAGE));
    await loading;
    expect(panel.loading).toBe(false);
  });

  it("shows the empty state when nothing matches", async () => {
    const { panel } = makePanel({ get: ok({ ...PAGE, count: 0, results: [], total: 0 }) });

    await panel.load();

    expect(panel.isEmpty).toBe(true);
    expect(panel.hasRows).toBe(false);
    expect(panel.pageText).toBe("Page 1, 0 applicants");
  });

  it("shows a plain error, never a blank panel, when the server answers 500", async () => {
    const { panel } = makePanel({ get: failed(500) });

    await panel.load();

    expect(panel.loadError).toBe(LOAD_ERROR);
    expect(panel.isEmpty).toBe(false);
  });

  it("names a bad filter when the server answers 422", async () => {
    const { panel } = makePanel({ get: failed(422, {}, { job: ["Enter a whole number."] }) });

    await panel.load();

    expect(panel.loadError).toBe("Enter a whole number.");
  });
});

describe("the Move dialog (AC4.1.5, AC4.1.10, AC4.1.11, AC4.6.4)", () => {
  it("offers only the row's allowed moves and marks a required reason", () => {
    const { panel } = makePanel();

    openDialog(panel, "applied");

    expect(panel.moveTitle).toBe("Move নুসরাত জাহান");
    expect(panel.dialog.options.map((option) => option.label)).toEqual([
      "Forward to Interview",
      "Back to Applied",
      "Reject",
      "Withdraw",
    ]);
    expect(panel.reasonRequired).toBe(true);
    panel.dialog.choice = "interview";
    expect(panel.reasonRequired).toBe(false);
    expect(panel.reasonCount).toBe("0 of 500 characters");
  });

  it("does not open for a row without moves", () => {
    const { panel } = makePanel();
    panel.rows = [toRow({ ...ROW, id: 9, step: "hired", allowed_moves: [] })];

    panel.openMove(clickOn(9));

    expect(panel.dialog.open).toBe(false);
  });

  it("checks the choice and the reason before sending", async () => {
    const { panel, api } = makePanel();
    openDialog(panel);

    await panel.sendMove();
    expect(panel.dialog.message).toBe(CHOOSE_MOVE);

    panel.dialog.choice = "applied";
    await panel.sendMove();
    expect(panel.dialog.fieldErrors).toEqual({ reason: REASON_REQUIRED });
    expect(api.post).not.toHaveBeenCalled();
    expect(clientProblem(SCREENING_MOVES[0], "x".repeat(501))).toEqual({
      message: "",
      fields: { reason: REASON_TOO_LONG },
    });
  });

  it("shows Moving and cannot send twice while the move is on its way", async () => {
    const { panel, api } = makePanel();
    let finish;
    api.post.mockReturnValue(new Promise((resolve) => (finish = resolve)));
    openDialog(panel, "interview");

    const sending = panel.sendMove();
    await panel.sendMove();

    expect(panel.dialog.sending).toBe(true);
    expect(panel.sendLabel).toBe("Moving…");
    expect(api.post).toHaveBeenCalledTimes(1);
    const escape = { preventDefault: vi.fn() };
    panel.cancelMove(escape);
    expect(escape.preventDefault).toHaveBeenCalled();
    finish(ok({ ...ROW, step: "interview", version: 3, allowed_moves: [] }));
    await sending;
  });

  it("on 200 updates the row, closes the dialog and refetches the counts", async () => {
    const moved = { ...ROW, step: "interview", version: 3, allowed_moves: [] };
    const { panel, api } = makePanel({ post: ok(moved) });
    const event = clickOn(ROW.id);
    panel.openMove(event);
    panel.dialog.choice = "interview";

    await panel.sendMove();

    expect(api.post).toHaveBeenCalledWith("/api/v1/applications/7/moves", {
      to_step: "interview",
      reason: "",
      version: 2,
    });
    expect(panel.rows[0].step_label).toBe("Interview");
    expect(panel.dialog.open).toBe(false);
    expect(event.currentTarget.focus).toHaveBeenCalled();
    expect(api.get).toHaveBeenCalledWith("/api/v1/applications?sort=newest");
  });

  it("on 409 keeps the dialog open with the message and refreshes the row", async () => {
    const conflict = failed(409, {
      current_step: "interview",
      allowed_moves: [{ to_step: "screening", kind: "back", reason_required: true }],
    }, {}, "This applicant was changed a moment ago.");
    const fresh = { ...ROW, step: "interview", version: 3, allowed_moves: conflict.data.allowed_moves };
    const { panel, api } = makePanel({ post: conflict, get: ok(fresh) });
    openDialog(panel, "interview");

    await panel.sendMove();

    expect(api.get).toHaveBeenCalledWith("/api/v1/applications/7");
    expect(panel.dialog.open).toBe(true);
    expect(panel.dialog.message).toBe("This applicant was changed a moment ago.");
    expect(panel.dialog.row.version).toBe(3);
    expect(panel.dialog.options.map((option) => option.to_step)).toEqual(["screening"]);
    expect(panel.rows[0].step).toBe("interview");
  });

  it("on 409 uses the refusal body when the applicant cannot be read again", async () => {
    const conflict = failed(409, { current_step: "hired", allowed_moves: [] });
    const { panel } = makePanel({ post: conflict, get: failed(500) });
    openDialog(panel, "interview");

    await panel.sendMove();

    expect(panel.rows[0].step_label).toBe("Hired");
    expect(panel.dialog.options).toEqual([]);
  });

  it("on 422 shows the reason message beside the reason field", async () => {
    const invalid = failed(422, {}, { reason: ["Enter a reason for this move."] }, "Some fields are invalid.");
    const { panel } = makePanel({ post: invalid });
    openDialog(panel, "applied");
    panel.dialog.reason = "x";

    await panel.sendMove();

    expect(panel.dialog.fieldErrors).toEqual({ reason: "Enter a reason for this move." });
    expect(panel.dialog.message).toBe("");
    expect(panel.dialog.open).toBe(true);
  });

  it("on 500 shows a plain error and leaves the row unchanged", async () => {
    const { panel } = makePanel({ post: failed(500) });
    openDialog(panel, "interview");

    await panel.sendMove();

    expect(panel.dialog.message).toBe(MOVE_ERROR);
    expect(panel.rows[0].step).toBe("screening");
  });

  it("uses the dialog element when the page has one", () => {
    const { panel } = makePanel();
    const element = { open: false, showModal: vi.fn(), close: vi.fn(), querySelector: vi.fn() };
    panel.$refs = { moveDialog: element };
    panel.$nextTick = (callback) => callback();

    openDialog(panel);
    expect(element.showModal).toHaveBeenCalled();
    element.open = true;
    panel.closeMove();
    expect(element.close).toHaveBeenCalled();
  });
});

describe("the history panel (AC4.7.1, AC4.7.6, AC4.7.7)", () => {
  const ENTRY = {
    id: 1,
    actor: { id: 1, name: "Tanvir Ahmed" },
    from_step: "applied",
    to_step: "screening",
    reason: "",
    created_at: "2026-06-14T04:00:00Z",
  };

  it("loads the moves for the applicant and offers the CV and the Move button", async () => {
    const { panel, api } = makePanel({ get: ok({ count: 1, page: 1, page_size: 100, results: [ENTRY] }) });

    await panel.openHistory(clickOn(ROW.id));

    expect(api.get).toHaveBeenCalledWith("/api/v1/applications/7/history?page=1&page_size=100");
    expect(panel.historyTitle).toBe("History of নুসরাত জাহান");
    expect(panel.history.entries[0].move_text).toBe("Applied → Screening");
    expect(panel.historyCvUrl).toBe("/api/v1/applications/7/cv");
    expect(panel.historyCanMove).toBe(true);
    expect(panel.historyEmpty).toBe(false);
  });

  it("says no moves have been made for an empty history", async () => {
    const { panel } = makePanel({ get: ok({ count: 0, page: 1, page_size: 100, results: [] }) });

    await panel.openHistory(clickOn(ROW.id));

    expect(panel.historyEmpty).toBe(true);
  });

  it("pages beyond 100 entries", async () => {
    const { panel, api } = makePanel({ get: ok({ count: 150, page: 1, page_size: 100, results: [ENTRY] }) });
    await panel.openHistory(clickOn(ROW.id));

    expect(panel.historyHasNext).toBe(true);
    expect(panel.historyHasPrevious).toBe(false);
    api.get.mockResolvedValue(ok({ count: 150, page: 2, page_size: 100, results: [ENTRY] }));
    await panel.nextHistoryPage();
    expect(panel.historyHasPrevious).toBe(true);
    await panel.previousHistoryPage();
    expect(api.get).toHaveBeenLastCalledWith("/api/v1/applications/7/history?page=1&page_size=100");
  });

  it("shows a plain error when the history cannot be loaded", async () => {
    const { panel } = makePanel({ get: failed(500) });

    await panel.openHistory(clickOn(ROW.id));

    expect(panel.history.error).toBe(HISTORY_ERROR);
    expect(panel.historyEmpty).toBe(false);
  });

  it("hands over to the Move dialog and closes, returning focus to its button", async () => {
    const { panel } = makePanel({ get: ok({ count: 0, page: 1, page_size: 100, results: [] }) });
    const event = clickOn(ROW.id);
    await panel.openHistory(event);

    panel.moveFromHistory();

    expect(panel.dialog.open).toBe(true);
    expect(panel.history.open).toBe(false);
    expect(event.currentTarget.focus).not.toHaveBeenCalled();
    panel.closeMove();
    expect(event.currentTarget.focus).toHaveBeenCalled();
    await panel.openHistory(event);
    panel.closeHistory();
    expect(panel.history.row).toBe(null);
  });
});

// u5-interviews: the Schedule dialog for an applicant at Interview (AC5.1.1, AC5.2.2, BR6.4).
describe("the Schedule dialog (AC5.1.1, AC5.1.2, AC5.2.2)", () => {
  const AT_INTERVIEW = { ...ROW, step: "interview" };

  function schedulePanel(post) {
    const api = {
      get: vi.fn().mockResolvedValue(ok(INTERVIEWERS)),
      post: vi.fn().mockResolvedValue(post),
    };
    const initial = { rows: [AT_INTERVIEW], counts: COUNTS, total: 1, paging: { count: 1, page: 1, page_size: 20 } };
    return { panel: applicantsPanel(api, initial, { read: () => "", write: vi.fn() }), api };
  }

  async function openFilled(panel) {
    await panel.openSchedule(clickOn(ROW.id));
    Object.assign(panel.slot, {
      interviewer: "2",
      startDate: "2026-06-15",
      startTime: "10:00",
      endDate: "2026-06-15",
      endTime: "11:00",
    });
  }

  it("is offered only for a row at Interview", async () => {
    const { panel } = makePanel();
    expect(toRow(ROW).can_schedule).toBe(false);
    expect(toRow(AT_INTERVIEW).can_schedule).toBe(true);

    await panel.openSchedule(clickOn(ROW.id));

    expect(panel.scheduleRow).toBe(null);
  });

  it("fetches the interviewers when it opens", async () => {
    const { panel, api } = schedulePanel(ok(BOOKED));

    await panel.openSchedule(clickOn(ROW.id));

    expect(api.get).toHaveBeenCalledWith("/api/v1/users?role=interviewer");
    expect(panel.scheduleTitle).toBe("Schedule an interview for নুসরাত জাহান");
    expect(panel.slot.interviewers.map((person) => person.name)).toEqual(["Farhana Islam"]);
  });

  it("on 201 books with the +06:00 offset, closes and says when", async () => {
    const { panel, api } = schedulePanel({ ...ok(BOOKED), status: 201 });
    await openFilled(panel);

    await panel.sendSchedule();

    expect(api.post).toHaveBeenCalledWith("/api/v1/interviews", {
      application: 7,
      interviewer: 2,
      starts_at: "2026-06-15T10:00:00+06:00",
      ends_at: "2026-06-15T11:00:00+06:00",
    });
    expect(panel.notice).toBe(
      "Interview booked for নুসরাত জাহান: 15 Jun 2026, 10:00 to 11:00 (Dhaka time).",
    );
    expect(panel.scheduleRow).toBe(null);
  });

  it("on 409 keeps the dialog open with the clash message", async () => {
    const { panel } = schedulePanel(failed(409, {}, {}, "The interviewer is busy at that time."));
    await openFilled(panel);

    await panel.sendSchedule();

    expect(panel.slot.message).toBe("The interviewer is busy at that time.");
    expect(panel.scheduleRow).not.toBe(null);
    expect(panel.scheduleLabel).toBe("Schedule");
  });

  it("on 422 shows the message beside the named field", async () => {
    const message = "The end must be after the start.";
    const { panel } = schedulePanel(failed(422, {}, { ends_at: [message] }, "Some fields are invalid."));
    await openFilled(panel);

    await panel.sendSchedule();

    expect(panel.slot.fieldErrors.ends_at).toBe(message);
  });

  it("on 500 shows a plain error, and Escape waits while a booking is sending", async () => {
    const { panel } = schedulePanel(failed(500));
    await openFilled(panel);
    await panel.sendSchedule();
    expect(panel.slot.message).toBe(SAVE_ERROR);

    const escape = { preventDefault: vi.fn() };
    panel.slot.sending = true;
    panel.keepScheduleWhileSending(escape);
    expect(escape.preventDefault).toHaveBeenCalled();
    expect(panel.scheduleLabel).toBe("Scheduling…");
    panel.slot.sending = false;
    panel.closeSchedule();
    expect(panel.scheduleRow).toBe(null);
  });
});

describe("the Offers dialog (u6-offers, US6.1, AC6.1.7)", () => {
  it("is offered for a row from Offer on, never before", () => {
    for (const step of ["offer", "hired", "rejected", "withdrawn"]) {
      expect(toRow({ ...ROW, step }).can_offer).toBe(true);
    }
    for (const step of ["applied", "screening", "interview"]) {
      expect(toRow({ ...ROW, step }).can_offer).toBe(false);
    }
  });

  it("loads the applicant's offers from the Applicants page", async () => {
    const atOffer = { ...ROW, step: "offer" };
    const api = { get: vi.fn().mockResolvedValue(ok({ count: 0, page: 1, page_size: 100, results: [] })) };
    const initial = { rows: [atOffer], counts: COUNTS, total: 1, paging: { count: 1, page: 1, page_size: 20 } };
    const panel = applicantsPanel(api, initial, { read: () => "", write: vi.fn() });

    await panel.openOffers(clickOn(ROW.id));

    expect(api.get).toHaveBeenCalledWith("/api/v1/applications/7/offers?page_size=100");
    expect(panel.offersTitle).toBe("Offers for নুসরাত জাহান");
    expect(panel.canCreateOffer).toBe(true);
  });

  it("does not open for a row before Offer", async () => {
    const { panel, api } = makePanel();

    await panel.openOffers(clickOn(ROW.id));

    expect(api.get).not.toHaveBeenCalled();
  });
});
