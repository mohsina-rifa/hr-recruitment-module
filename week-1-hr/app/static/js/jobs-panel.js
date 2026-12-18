// The recruiter's jobs panel: create, edit and publish. The list itself is
// rendered by the server; after a successful change the page reloads, so the
// server stays the only source of truth.
import { fieldMessages } from "./api.js";

export const EMPTY_FORM = Object.freeze({
  title: "",
  description: "",
  department: "",
  location: "",
  employment_type: "permanent",
  salary_min: "",
  salary_max: "",
  openings: "1",
  deadline: "",
});

const NUMBER_FIELDS = new Set(["salary_min", "salary_max", "openings"]);
const WHOLE_NUMBER = /^-?\d+$/;

// Numbers go as numbers when they look like whole numbers; anything else is
// sent as typed so the server's 422 names the field.
export function buildJobPayload(form) {
  const payload = {};
  for (const name of Object.keys(EMPTY_FORM)) {
    const text = String(form[name] ?? "").trim();
    payload[name] = NUMBER_FIELDS.has(name) && WHOLE_NUMBER.test(text) ? Number(text) : text;
  }
  return payload;
}

export function jobToForm(job) {
  return Object.fromEntries(
    Object.keys(EMPTY_FORM).map((name) => [name, String(job[name] ?? "")]),
  );
}

export function canPublish(job) {
  return job.status === "draft";
}

export function canClose(job) {
  return job.status === "published";
}

// The server decides whether a job still takes applications; it sends that as can_reopen.
export function canReopen(job) {
  return job.can_reopen === true;
}

// Openings left blank keeps the job's current number; anything typed goes to the server.
export function buildReopenPayload(form) {
  const payload = { deadline: String(form.deadline ?? "").trim() };
  const openings = String(form.openings ?? "").trim();
  if (openings !== "") {
    payload.openings = WHOLE_NUMBER.test(openings) ? Number(openings) : openings;
  }
  return payload;
}

export function findJob(jobs, id) {
  return jobs.find((job) => String(job.id) === String(id));
}

// Outside the form (for example a refused publish) the field messages are the explanation.
export function errorSummary(result) {
  const messages = Object.values(fieldMessages(result.fields));
  return messages.length > 0 ? messages.join(" ") : result.message;
}

export function jobsPanel(api, jobs, reload) {
  return {
    jobs,
    form: { ...EMPTY_FORM },
    errors: {},
    message: "",
    editingId: null,
    formOpen: false,
    sending: false,

    get formTitle() {
      return this.editingId === null ? "Create job" : "Edit job";
    },

    startCreate() {
      this.editingId = null;
      this.form = { ...EMPTY_FORM };
      this.openForm();
    },

    startEdit(event) {
      const job = findJob(this.jobs, event.currentTarget.dataset.jobId);
      if (!job) {
        this.message = "This job is no longer on the page. Reload to see the latest list.";
        return;
      }
      this.editingId = job.id;
      this.form = jobToForm(job);
      this.openForm();
    },

    openForm() {
      this.errors = {};
      this.message = "";
      this.formOpen = true;
    },

    cancel() {
      this.formOpen = false;
      this.errors = {};
      this.message = "";
    },

    async save() {
      const payload = buildJobPayload(this.form);
      this.sending = true;
      const result =
        this.editingId === null
          ? await api.post("/api/v1/jobs", payload)
          : await api.patch(`/api/v1/jobs/${this.editingId}`, payload);
      this.sending = false;
      if (result.ok) {
        reload();
        return;
      }
      this.errors = fieldMessages(result.fields);
      this.message = result.message;
    },

    async publish(event) {
      const job = findJob(this.jobs, event.currentTarget.dataset.jobId);
      if (!job || !canPublish(job)) {
        this.message = "Only a draft job can be published.";
        return;
      }
      await this.sendAction(`/api/v1/jobs/${job.id}/publish`);
    },

    // A state change with no form: reload on success, explain a refusal in the message line.
    async sendAction(url, ...body) {
      this.sending = true;
      const result = await api.post(url, ...body);
      this.sending = false;
      if (result.ok) {
        reload();
        return result;
      }
      this.message = errorSummary(result);
      return result;
    },

    // Close now asks first, in the panel, because job seekers lose the job at once.
    closeId: null,

    get closeOpen() {
      return this.closeId !== null;
    },

    get closePrompt() {
      const job = findJob(this.jobs, this.closeId);
      return job ? `Close "${job.title}" now? Job seekers can no longer apply.` : "";
    },

    startClose(event) {
      const job = findJob(this.jobs, event.currentTarget.dataset.jobId);
      this.message = "";
      if (!job || !canClose(job)) {
        this.message = "Only a published job can be closed.";
        return;
      }
      this.closeId = job.id;
      this.$nextTick?.(() => this.$refs.confirmClose.focus());
    },

    cancelClose() {
      this.closeId = null;
    },

    async confirmClose() {
      const jobId = this.closeId;
      this.closeId = null;
      await this.sendAction(`/api/v1/jobs/${jobId}/close`);
    },

    reopenId: null,
    reopenForm: { deadline: "", openings: "" },
    reopenErrors: {},

    get reopenOpen() {
      return this.reopenId !== null;
    },

    get reopenTitle() {
      const job = findJob(this.jobs, this.reopenId);
      return job ? `Reopen "${job.title}"` : "Reopen job";
    },

    startReopen(event) {
      const job = findJob(this.jobs, event.currentTarget.dataset.jobId);
      this.message = "";
      if (!job || !canReopen(job)) {
        this.message = "Only a job that no longer takes applications can be reopened.";
        return;
      }
      this.reopenId = job.id;
      this.reopenForm = { deadline: "", openings: "" };
      this.reopenErrors = {};
    },

    cancelReopen() {
      this.reopenId = null;
      this.reopenErrors = {};
    },

    async saveReopen() {
      const result = await this.sendAction(
        `/api/v1/jobs/${this.reopenId}/reopen`,
        buildReopenPayload(this.reopenForm),
      );
      if (!result.ok) {
        // The form stays open with each message beside its field.
        this.reopenErrors = fieldMessages(result.fields);
        this.message = result.message;
      }
    },
  };
}
