// The recruiter's applicants panel: filters and paging kept in the link, the Move
// dialog and the history panel. The server rendered the first page; this script
// takes over from the same data and talks to the API through api.js. Names and
// reasons reach the page through x-text only, never as HTML. Rows at Interview also offer
// the Schedule dialog (u5-interviews, BR6.4); rows from Offer on offer the Offers dialog
// (offers-panel.js, u6-offers).
import { fieldMessages } from "./api.js";
import { dialogControls } from "./dialogs.js";
import { dhakaDayTime, emptySlot, loadInterviewers, slotText, submitSlot } from "./interview-slot.js";
import { canHaveOffers, offersPanel } from "./offers-panel.js";
import { buildQuery, compose, fetchPage, listView, pageNavigation } from "./staff-list.js";

export const STEP_LABELS = Object.freeze({
  applied: "Applied",
  screening: "Screening",
  interview: "Interview",
  offer: "Offer",
  hired: "Hired",
  rejected: "Rejected",
  withdrawn: "Withdrawn",
});
export const FILTER_NAMES = ["job", "step", "sort", "page", "page_size"];
export const REASON_MAX = 500;
export const LOAD_ERROR = "The applicants could not be loaded. Please try again.";
export const MOVE_ERROR = "The move could not be saved. Please try again.";
export const HISTORY_ERROR = "The history could not be loaded. Please try again.";
export const CHOOSE_MOVE = "Choose a move.";
export const REASON_REQUIRED = "Enter a reason for this move.";
export const REASON_TOO_LONG = `Enter a reason of at most ${REASON_MAX} characters.`;
const HISTORY_PAGE_SIZE = 100;

const MOVE_LABELS = {
  forward: (step) => `Forward to ${step}`,
  back: (step) => `Back to ${step}`,
  reject: () => "Reject",
  withdraw: () => "Withdraw",
  undo_reject: (step) => `Undo rejection (back to ${step})`,
};

// Dhaka has no daylight saving, so one formatter serves every date (BR3.2).
const DHAKA_DAY = new Intl.DateTimeFormat("en-GB", {
  timeZone: "Asia/Dhaka",
  day: "numeric",
  month: "short",
  year: "numeric",
});

export function dhakaDay(instant) {
  return DHAKA_DAY.format(new Date(instant));
}

export function dhakaTime(instant) {
  return `${dhakaDayTime(instant)} (Dhaka time)`;
}

export function moveLabel(move) {
  return MOVE_LABELS[move.kind](STEP_LABELS[move.to_step]);
}

// What the table and the dialog show for one applicant, worked out once per answer.
export function toRow(row) {
  return {
    ...row,
    step_label: STEP_LABELS[row.step],
    applied_text: dhakaDay(row.created_at),
    has_moves: row.allowed_moves.length > 0,
    can_schedule: row.step === "interview",
    can_offer: canHaveOffers(row),
    options: row.allowed_moves.map((move) => ({ ...move, label: moveLabel(move) })),
  };
}

export function toEntry(entry) {
  return {
    ...entry,
    move_text: `${STEP_LABELS[entry.from_step]} → ${STEP_LABELS[entry.to_step]}`,
    when_text: `${dhakaTime(entry.created_at)}, by ${entry.actor.name}`,
  };
}

// The sort select has no empty choice, so a link without one means the default, newest.
export function readFilters(search) {
  const params = new URLSearchParams(search);
  const filters = Object.fromEntries(FILTER_NAMES.map((name) => [name, params.get(name) ?? ""]));
  return { ...filters, sort: filters.sort || "newest" };
}

export function filterQuery(filters) {
  return buildQuery(filters, FILTER_NAMES);
}

// The client checks are a convenience only; the server decides (frontend-components.md).
export function clientProblem(move, reason) {
  if (!move) {
    return { message: CHOOSE_MOVE, fields: {} };
  }
  const text = reason.trim();
  if (move.reason_required && text === "") {
    return { message: "", fields: { reason: REASON_REQUIRED } };
  }
  if (text.length > REASON_MAX) {
    return { message: "", fields: { reason: REASON_TOO_LONG } };
  }
  return null;
}

// A refusal's message goes beside the moves; a reason message goes beside the reason field.
export function refusalMessages(result) {
  if (result.status === 409 || result.status === 422) {
    const fields = fieldMessages(result.fields);
    const general = fields.to_step || fields.version || (fields.reason ? "" : result.message);
    return { message: general, fields };
  }
  return { message: MOVE_ERROR, fields: {} };
}

function emptyDialog() {
  return { open: false, row: null, options: [], choice: "", reason: "", sending: false, message: "", fieldErrors: {} };
}

function emptyHistory() {
  return { open: false, row: null, entries: [], page: 1, count: 0, loading: false, error: "" };
}

export function applicantsPanel(api, initial, link) {
  const paging = initial.paging ?? {};
  const source = { api, link, path: "/api/v1/applications", names: FILTER_NAMES, error: LOAD_ERROR };
  return compose(listView, pageNavigation, dialogControls, offersPanel(api), {
    filters: readFilters(link.read()),
    rows: (initial.rows ?? []).map(toRow),
    counts: initial.counts ?? {},
    total: initial.total ?? 0,
    paging: { count: paging.count ?? 0, page: paging.page ?? 1, page_size: paging.page_size ?? 20 },
    loading: false,
    loadError: "",
    dialog: emptyDialog(),
    history: emptyHistory(),
    slot: emptySlot(),
    scheduleRow: null,
    notice: "",
    opener: null,

    get pageText() {
      const count = this.paging.count;
      return `Page ${this.paging.page}, ${count} applicant${count === 1 ? "" : "s"}`;
    },

    get previousUrl() {
      return this.paging.page > 1 ? filterQuery({ ...this.filters, page: this.paging.page - 1 }) : "";
    },

    get nextUrl() {
      const shown = this.paging.page * this.paging.page_size;
      return shown < this.paging.count ? filterQuery({ ...this.filters, page: this.paging.page + 1 }) : "";
    },

    async load() {
      const data = await fetchPage(this, source);
      if (data) {
        this.showPage(data);
      }
    },

    showPage(data) {
      this.rows = data.results.map(toRow);
      this.counts = data.counts;
      this.total = data.total;
      this.paging = { count: data.count, page: data.page, page_size: data.page_size };
      this.filters.page = String(data.page);
    },

    // Counts only, after a move: the rows already show the move.
    async refreshCounts() {
      const result = await api.get(`/api/v1/applications${filterQuery(this.filters)}`);
      if (result.ok) {
        this.counts = result.data.counts;
        this.total = result.data.total;
      }
    },

    replaceRow(fresh) {
      this.rows = this.rows.map((row) => (row.id === fresh.id ? fresh : row));
    },

    openMove(event) {
      const row = this.findRow(event.currentTarget.dataset.id);
      if (!row || !row.has_moves) {
        return;
      }
      this.opener = event.currentTarget;
      this.startMove(row);
    },

    startMove(row) {
      this.dialog = { ...emptyDialog(), open: true, row, options: row.options };
      this.showDialog("moveDialog");
    },

    get moveTitle() {
      return this.dialog.row ? `Move ${this.dialog.row.full_name}` : "Move";
    },

    get chosenMove() {
      return this.dialog.options.find((option) => option.to_step === this.dialog.choice);
    },

    get reasonRequired() {
      return Boolean(this.chosenMove?.reason_required);
    },

    get reasonCount() {
      return `${this.dialog.reason.length} of ${REASON_MAX} characters`;
    },

    get sendLabel() {
      return this.dialog.sending ? "Moving…" : "Send move";
    },

    // Escape closes the dialog, except while a move is on its way.
    cancelMove(event) {
      if (this.dialog.sending) {
        event.preventDefault();
      }
    },

    closeMove() {
      this.closeDialog("moveDialog", this.moveClosed);
    },

    moveClosed() {
      this.dialog = emptyDialog();
      this.restoreFocus();
    },

    async sendMove() {
      if (this.dialog.sending) {
        return;
      }
      const problem = clientProblem(this.chosenMove, this.dialog.reason);
      if (problem) {
        this.dialog.message = problem.message;
        this.dialog.fieldErrors = problem.fields;
        return;
      }
      const row = this.dialog.row;
      this.dialog.sending = true;
      this.dialog.message = "";
      this.dialog.fieldErrors = {};
      const result = await api.post(`/api/v1/applications/${row.id}/moves`, {
        to_step: this.dialog.choice,
        reason: this.dialog.reason,
        version: row.version,
      });
      this.dialog.sending = false;
      if (result.ok) {
        this.replaceRow(toRow(result.data));
        this.closeMove();
        await this.refreshCounts();
        return;
      }
      await this.showRefusal(result, row);
    },

    // The dialog stays open with the message beside the control (AC4.6.4). After a 409
    // the row is brought up to date, so the next try starts from the current step.
    async showRefusal(result, row) {
      const { message, fields } = refusalMessages(result);
      if (result.status === 409 && result.data.current_step) {
        await this.refreshRow(row, result.data);
      }
      this.dialog.message = message;
      this.dialog.fieldErrors = fields;
    },

    async refreshRow(row, conflict) {
      const fresh = await api.get(`/api/v1/applications/${row.id}`);
      const data = fresh.ok
        ? fresh.data
        : { ...row, step: conflict.current_step, allowed_moves: conflict.allowed_moves };
      const updated = toRow(data);
      this.replaceRow(updated);
      this.dialog.row = updated;
      this.dialog.options = updated.options;
      this.dialog.choice = "";
    },

    async openHistory(event) {
      const row = this.findRow(event.currentTarget.dataset.id);
      if (!row) {
        return;
      }
      this.opener = event.currentTarget;
      this.history = { ...emptyHistory(), open: true, row };
      this.showDialog("historyDialog");
      await this.loadHistory(1);
    },

    async loadHistory(page) {
      this.history.loading = true;
      this.history.error = "";
      const id = this.history.row.id;
      const result = await api.get(
        `/api/v1/applications/${id}/history?page=${page}&page_size=${HISTORY_PAGE_SIZE}`,
      );
      this.history.loading = false;
      if (!result.ok) {
        this.history.entries = [];
        this.history.error = HISTORY_ERROR;
        return;
      }
      this.history.entries = result.data.results.map(toEntry);
      this.history.page = result.data.page;
      this.history.count = result.data.count;
    },

    get historyTitle() {
      return this.history.row ? `History of ${this.history.row.full_name}` : "History";
    },

    get historyEmpty() {
      return !this.history.loading && this.history.error === "" && this.history.entries.length === 0;
    },

    get historyHasPrevious() {
      return this.history.page > 1;
    },

    get historyHasNext() {
      return this.history.page * HISTORY_PAGE_SIZE < this.history.count;
    },

    get historyCvUrl() {
      return this.history.row ? `/api/v1/applications/${this.history.row.id}/cv` : "#";
    },

    get historyCanMove() {
      return Boolean(this.findRow(this.history.row?.id)?.has_moves);
    },

    async previousHistoryPage() {
      await this.loadHistory(this.history.page - 1);
    },

    async nextHistoryPage() {
      await this.loadHistory(this.history.page + 1);
    },

    closeHistory() {
      this.closeDialog("historyDialog", this.historyClosed);
    },

    historyClosed() {
      this.history = emptyHistory();
      // When the history handed over to the Move dialog, focus stays there.
      if (!this.dialog.open) {
        this.restoreFocus();
      }
    },

    moveFromHistory() {
      const row = this.findRow(this.history.row.id);
      this.dialog = { ...emptyDialog(), open: true, row, options: row.options };
      this.closeHistory();
      this.showDialog("moveDialog");
    },

    // The Schedule dialog, for an applicant at Interview (BR6.4).
    async openSchedule(event) {
      const row = this.findRow(event.currentTarget.dataset.id);
      if (!row || !row.can_schedule) {
        return;
      }
      this.opener = event.currentTarget;
      this.scheduleRow = row;
      this.slot = emptySlot();
      this.notice = "";
      this.showDialog("scheduleDialog");
      await loadInterviewers(api, this.slot);
    },

    get scheduleTitle() {
      return this.scheduleRow ? `Schedule an interview for ${this.scheduleRow.full_name}` : "Schedule an interview";
    },

    get scheduleLabel() {
      return this.slot.sending ? "Scheduling…" : "Schedule";
    },

    // On 409 or 422 the dialog stays open with the message (W1 step 5).
    async sendSchedule() {
      const row = this.scheduleRow;
      const booked = await submitSlot(this.slot, (body) =>
        api.post("/api/v1/interviews", { application: row.id, ...body }),
      );
      if (booked) {
        this.notice = `Interview booked for ${row.full_name}: ${slotText(booked.starts_at, booked.ends_at)}.`;
        this.closeSchedule();
      }
    },

    // Escape closes the dialog, except while a booking is on its way.
    keepScheduleWhileSending(event) {
      if (this.slot.sending) {
        event.preventDefault();
      }
    },

    closeSchedule() {
      this.closeDialog("scheduleDialog", this.scheduleClosed);
    },

    scheduleClosed() {
      this.scheduleRow = null;
      this.slot = emptySlot();
      this.restoreFocus();
    },
  });
}
