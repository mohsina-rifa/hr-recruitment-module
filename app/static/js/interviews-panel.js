// The recruiter's Interviews panel: filters and paging kept in the link, and the Reschedule
// and Cancel dialogs. The server rendered the first page; this script takes over from the
// same data and talks to the API through api.js. Names, notes and reasons reach the page
// through x-text only, never as HTML (NFR5.28).
import { dialogControls, submitField } from "./dialogs.js";
import { emptySlot, loadInterviewers, slotFromInterview, slotText, submitSlot } from "./interview-slot.js";
import { buildQuery, compose, fetchPage, listView, pageNavigation } from "./staff-list.js";

export const STATUS_LABELS = Object.freeze({
  scheduled: "Scheduled",
  completed: "Completed",
  cancelled: "Cancelled",
});
export const FILTER_NAMES = ["status", "interviewer", "page", "page_size"];
export const REASON_MAX = 500;
export const LOAD_ERROR = "The interviews could not be loaded. Please try again.";
export const CANCEL_ERROR = "The interview could not be cancelled. Please try again.";
export const NOTHING_CHANGED = "Change the interviewer, the start or the end first.";
export const REASON_TOO_LONG = `Enter a reason of at most ${REASON_MAX} characters.`;

// What a list row shows, worked out once per answer. `now` decides whether an interview
// has ended and can be completed; the server checks that again (BR4.2).
export function toInterview(row, now) {
  const isScheduled = row.status === "scheduled";
  return {
    ...row,
    slot_text: slotText(row.starts_at, row.ends_at),
    status_label: STATUS_LABELS[row.status],
    is_scheduled: isScheduled,
    can_complete: isScheduled && new Date(row.ends_at) <= now,
  };
}

export function toPaging(data) {
  return { count: data.count ?? 0, page: data.page ?? 1, page_size: data.page_size ?? 20 };
}

export function pageText(paging) {
  return `Page ${paging.page}, ${paging.count} interview${paging.count === 1 ? "" : "s"}`;
}

// The link to the page `offset` away from the current one, or "" when there is none.
export function pageLink(filters, paging, names, offset) {
  const page = paging.page + offset;
  const last = Math.max(1, Math.ceil(paging.count / paging.page_size));
  return page >= 1 && page <= last ? buildQuery({ ...filters, page }, names) : "";
}

export function readQuery(search, names) {
  const params = new URLSearchParams(search);
  return Object.fromEntries(names.map((name) => [name, params.get(name) ?? ""]));
}

// The list getters and the answer handling of both interview lists.
export const interviewList = {
  get pageText() {
    return pageText(this.paging);
  },

  get previousUrl() {
    return pageLink(this.filters, this.paging, this.queryNames, -1);
  },

  get nextUrl() {
    return pageLink(this.filters, this.paging, this.queryNames, 1);
  },

  showPage(data) {
    this.rows = data.results.map((row) => toInterview(row, this.clock()));
    this.paging = toPaging(data);
    this.filters.page = String(data.page);
  },

  replaceRow(fresh) {
    const row = toInterview(fresh, this.clock());
    this.rows = this.rows.map((current) => (current.id === row.id ? row : current));
  },
};

// Only what the dialog changed is sent (W2 step 2); `null` means nothing changed.
export function changedFields(body, row) {
  const changed = {};
  if (body.interviewer !== row.interviewer.id) {
    changed.interviewer = body.interviewer;
  }
  for (const name of ["starts_at", "ends_at"]) {
    if (new Date(body[name]).getTime() !== new Date(row[name]).getTime()) {
      changed[name] = body[name];
    }
  }
  return Object.keys(changed).length ? changed : null;
}

export function reasonProblem(reason) {
  return reason.trim().length > REASON_MAX ? REASON_TOO_LONG : "";
}

function emptyCancel() {
  return { row: null, reason: "", sending: false, message: "", fieldErrors: {} };
}

export function interviewsPanel(api, initial, link, clock = () => new Date()) {
  const source = { api, link, path: "/api/v1/interviews", names: FILTER_NAMES, error: LOAD_ERROR };
  return compose(listView, pageNavigation, dialogControls, interviewList, {
    queryNames: FILTER_NAMES,
    clock,
    filters: readQuery(link.read(), FILTER_NAMES),
    rows: (initial.rows ?? []).map((row) => toInterview(row, clock())),
    paging: toPaging(initial.paging ?? {}),
    loading: false,
    loadError: "",
    notice: "",
    slot: emptySlot(),
    rescheduleRow: null,
    cancel: emptyCancel(),
    opener: null,

    async load() {
      this.notice = "";
      const data = await fetchPage(this, source);
      if (data) {
        this.showPage(data);
      }
    },

    // Escape closes a dialog, except while its change is on its way.
    keepWhileSending(event) {
      if (this.slot.sending || this.cancel.sending) {
        event.preventDefault();
      }
    },

    scheduledRow(event) {
      const row = this.findRow(event.currentTarget.dataset.id);
      if (row?.is_scheduled) {
        this.opener = event.currentTarget;
      }
      return row?.is_scheduled ? row : null;
    },

    async openReschedule(event) {
      const row = this.scheduledRow(event);
      if (!row) {
        return;
      }
      this.rescheduleRow = row;
      this.slot = slotFromInterview(row);
      this.showDialog("rescheduleDialog");
      await loadInterviewers(api, this.slot);
    },

    get rescheduleTitle() {
      const row = this.rescheduleRow;
      return row ? `Reschedule the interview with ${row.application.name}` : "Reschedule the interview";
    },

    get rescheduleLabel() {
      return this.slot.sending ? "Saving…" : "Save new time";
    },

    async sendReschedule() {
      const row = this.rescheduleRow;
      const saved = await submitSlot(this.slot, (body) => {
        const changed = changedFields(body, row);
        if (!changed) {
          return Promise.resolve({ ok: false, status: 422, fields: {}, message: NOTHING_CHANGED });
        }
        return api.patch(`/api/v1/interviews/${row.id}`, changed);
      });
      if (saved) {
        this.replaceRow(saved);
        this.notice = `The interview with ${row.application.name} is now ${slotText(saved.starts_at, saved.ends_at)}.`;
        this.closeReschedule();
      }
    },

    closeReschedule() {
      this.closeDialog("rescheduleDialog", this.rescheduleClosed);
    },

    rescheduleClosed() {
      this.rescheduleRow = null;
      this.slot = emptySlot();
      this.restoreFocus();
    },

    openCancel(event) {
      const row = this.scheduledRow(event);
      if (!row) {
        return;
      }
      this.cancel = { ...emptyCancel(), row };
      this.showDialog("cancelDialog");
    },

    get cancelTitle() {
      const row = this.cancel.row;
      return row ? `Cancel the interview with ${row.application.name}` : "Cancel the interview";
    },

    get cancelLabel() {
      return this.cancel.sending ? "Cancelling…" : "Cancel interview";
    },

    get reasonCount() {
      return `${this.cancel.reason.length} of ${REASON_MAX} characters`;
    },

    async sendCancel() {
      const row = this.cancel.row;
      const cancelled = await submitField(this.cancel, "reason", {
        check: reasonProblem,
        send: (body) => api.post(`/api/v1/interviews/${row.id}/cancel`, body),
        failure: CANCEL_ERROR,
      });
      if (cancelled) {
        this.replaceRow(cancelled);
        this.notice = `The interview with ${row.application.name} is cancelled.`;
        this.closeCancel();
      }
    },

    closeCancel() {
      this.closeDialog("cancelDialog", this.cancelClosed);
    },

    cancelClosed() {
      this.cancel = emptyCancel();
      this.restoreFocus();
    },
  });
}
