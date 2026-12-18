// The interviewer's My interviews: only their own interviews (BR4.1), refreshed from the API
// when the page opens, so a failed load shows its message instead of a blank page
// (AC5.5.12), and the Complete dialog with its required note (BR4.3). Notes reach the page
// through x-text only.
import { dialogControls, submitField } from "./dialogs.js";
import { interviewList, readQuery, toInterview, toPaging } from "./interviews-panel.js";
import { compose, fetchPage, listView, pageNavigation } from "./staff-list.js";

export const NOTE_MAX = 1000;
export const PAGE_NAMES = ["page", "page_size"];
export const LOAD_ERROR = "Your interviews could not be loaded. Please try again.";
export const COMPLETE_ERROR = "The interview could not be completed. Please try again.";
export const NOTE_REQUIRED = "Write a note about the interview.";
export const NOTE_TOO_LONG = "Write a note of at most 1,000 characters.";

// The client check is a convenience only; the server decides.
export function noteProblem(note) {
  const text = note.trim();
  if (text === "") {
    return NOTE_REQUIRED;
  }
  return text.length > NOTE_MAX ? NOTE_TOO_LONG : "";
}

function emptyComplete() {
  return { row: null, note: "", sending: false, message: "", fieldErrors: {} };
}

export function myInterviews(api, initial, link, clock = () => new Date()) {
  const source = { api, link, path: "/api/v1/my/interviews", names: PAGE_NAMES, error: LOAD_ERROR };
  return compose(listView, pageNavigation, dialogControls, interviewList, {
    queryNames: PAGE_NAMES,
    clock,
    filters: readQuery(link.read(), PAGE_NAMES),
    rows: (initial.rows ?? []).map((row) => toInterview(row, clock())),
    paging: toPaging(initial.paging ?? {}),
    loading: false,
    loadError: "",
    complete: emptyComplete(),
    opener: null,

    // Alpine runs init() when the component starts.
    async init() {
      await this.load();
    },

    async load() {
      const data = await fetchPage(this, source);
      if (data) {
        this.showPage(data);
      }
    },

    openComplete(event) {
      const row = this.findRow(event.currentTarget.dataset.id);
      if (!row?.can_complete) {
        return;
      }
      this.opener = event.currentTarget;
      this.complete = { ...emptyComplete(), row };
      this.showDialog("completeDialog");
    },

    get completeTitle() {
      const row = this.complete.row;
      return row ? `Complete the interview with ${row.application.name}` : "Complete the interview";
    },

    get completeLabel() {
      return this.complete.sending ? "Saving…" : "Mark completed";
    },

    get noteCount() {
      return `${this.complete.note.length} of ${NOTE_MAX} characters`;
    },

    keepWhileSending(event) {
      if (this.complete.sending) {
        event.preventDefault();
      }
    },

    async sendComplete() {
      const row = this.complete.row;
      const done = await submitField(this.complete, "note", {
        check: noteProblem,
        send: (body) => api.post(`/api/v1/my/interviews/${row.id}/complete`, body),
        failure: COMPLETE_ERROR,
      });
      if (done) {
        this.replaceRow(done);
        this.closeComplete();
      }
    },

    closeComplete() {
      this.closeDialog("completeDialog", this.completeClosed);
    },

    completeClosed() {
      this.complete = emptyComplete();
      this.restoreFocus();
    },
  });
}
