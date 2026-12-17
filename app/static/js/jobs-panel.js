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
      this.sending = true;
      const result = await api.post(`/api/v1/jobs/${job.id}/publish`);
      this.sending = false;
      if (result.ok) {
        reload();
        return;
      }
      this.message = errorSummary(result);
    },
  };
}
