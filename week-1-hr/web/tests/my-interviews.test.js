import { describe, expect, it, vi } from "vitest";
import {
  COMPLETE_ERROR,
  LOAD_ERROR,
  NOTE_REQUIRED,
  NOTE_TOO_LONG,
  myInterviews,
  noteProblem,
} from "../../app/static/js/my-interviews.js";
import {
  AT_END,
  BEFORE_END,
  INTERVIEW,
  answer,
  clickOn,
  fakeApi,
  fakeLink,
  page,
  refusal,
} from "./interview-fixtures.js";

const NOTE = "ভালো উত্তর দিয়েছেন।";

function makeList({ search = "", clock = () => AT_END, ...answers } = {}) {
  const api = fakeApi(answers);
  const link = fakeLink(search);
  const initial = { rows: [INTERVIEW], paging: { count: 1, page: 1, page_size: 20 } };
  return { list: myInterviews(api, initial, link, clock), api, link };
}

describe("loading My interviews (AC5.5.1, AC5.5.9, AC5.5.12)", () => {
  it("fetches the interviewer's own list when the page opens, keeping the page in the link", async () => {
    const { list, api, link } = makeList({ search: "?page=2&status=x" });

    await list.init();

    expect(link.write).toHaveBeenCalledWith("?page=2");
    expect(api.get).toHaveBeenCalledWith("/api/v1/my/interviews?page=2");
    expect(list.rows[0].slot_text).toBe("15 Jun 2026, 10:00 to 11:00 (Dhaka time)");
  });

  it("shows its error, never a blank page, when the list cannot be loaded", async () => {
    const { list } = makeList({ list: refusal(500) });

    await list.init();

    expect(list.loadError).toBe(LOAD_ERROR);
    expect(list.rows).toEqual([]);
    expect(list.isEmpty).toBe(false);
  });

  it("shows the empty state when there are no interviews", async () => {
    const { list } = makeList({ list: answer(page([])) });

    await list.load();

    expect(list.isEmpty).toBe(true);
    expect(list.pageText).toBe("Page 1, 0 interviews");
    expect(list.nextUrl).toBe("");
  });
});

describe("the Complete dialog (AC5.5.4, AC5.5.5, AC5.5.6)", () => {
  it("does not open before the interview has ended", () => {
    const { list } = makeList({ clock: () => BEFORE_END });

    list.openComplete(clickOn(INTERVIEW.id));

    expect(list.complete.row).toBe(null);
  });

  it("requires a note and checks its length before sending", async () => {
    const { list, api } = makeList();
    list.openComplete(clickOn(INTERVIEW.id));

    await list.sendComplete();
    expect(list.complete.fieldErrors.note).toBe(NOTE_REQUIRED);
    list.complete.note = "   ";
    await list.sendComplete();
    expect(list.complete.fieldErrors.note).toBe(NOTE_REQUIRED);
    list.complete.note = "ক".repeat(1001);
    await list.sendComplete();
    expect(list.complete.fieldErrors.note).toBe(NOTE_TOO_LONG);

    expect(noteProblem("ক".repeat(1000))).toBe("");
    expect(api.post).not.toHaveBeenCalled();
  });

  it("completes with the note and shows the row as Completed on 200", async () => {
    const done = { ...INTERVIEW, status: "completed", note: NOTE, completed_at: "2026-06-15T05:00:00Z" };
    const { list, api } = makeList({ post: answer(done) });
    const event = clickOn(INTERVIEW.id);
    list.openComplete(event);
    list.complete.note = NOTE;

    expect(list.completeTitle).toBe("Complete the interview with নুসরাত জাহান");
    expect(list.noteCount).toBe(`${NOTE.length} of 1000 characters`);
    await list.sendComplete();

    expect(api.post).toHaveBeenCalledWith("/api/v1/my/interviews/5/complete", { note: NOTE });
    expect(list.rows[0]).toMatchObject({ status_label: "Completed", note: NOTE, can_complete: false });
    expect(list.complete.row).toBe(null);
    expect(event.currentTarget.focus).toHaveBeenCalled();
  });

  it("keeps the dialog open with the message on 409 and a plain error on 500", async () => {
    const { list, api } = makeList({ post: refusal(409, {}, "An interview can be completed only once it has ended.") });
    list.openComplete(clickOn(INTERVIEW.id));
    list.complete.note = NOTE;

    await list.sendComplete();
    expect(list.complete.message).toBe("An interview can be completed only once it has ended.");

    api.post.mockResolvedValueOnce(refusal(500));
    await list.sendComplete();
    expect(list.complete.message).toBe(COMPLETE_ERROR);
  });

  it("shows the server's note message beside the field on 422", async () => {
    const { list } = makeList({ post: refusal(422, { note: [NOTE_REQUIRED] }, "Some fields are invalid.") });
    list.openComplete(clickOn(INTERVIEW.id));
    list.complete.note = NOTE;

    await list.sendComplete();

    expect(list.complete.fieldErrors.note).toBe(NOTE_REQUIRED);
    expect(list.complete.message).toBe("");
  });

  it("shows Saving and cannot be sent twice, and Escape waits while sending", async () => {
    let finish = () => {};
    const { list, api } = makeList();
    api.post.mockReturnValueOnce(
      new Promise((resolve) => {
        finish = () => resolve(answer({ ...INTERVIEW, status: "completed", note: NOTE }));
      }),
    );
    list.openComplete(clickOn(INTERVIEW.id));
    list.complete.note = NOTE;

    const sending = list.sendComplete();
    expect(list.completeLabel).toBe("Saving…");
    await list.sendComplete();
    const escape = { preventDefault: vi.fn() };
    list.keepWhileSending(escape);
    finish();
    await sending;

    expect(api.post).toHaveBeenCalledTimes(1);
    expect(escape.preventDefault).toHaveBeenCalled();
    expect(list.completeLabel).toBe("Mark completed");
  });
});
