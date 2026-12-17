// The apply form with JavaScript on (BR5.1, BR5.3, BR5.4): checks the CV in the browser,
// sends the form to the API without a reload and keeps every answer when it is refused.
// Without JavaScript the same form posts to the job page (applications/views.py).
import { fieldMessages } from "./api.js";

export const CV_MAX_BYTES = 5 * 1024 * 1024;
export const MESSAGES = Object.freeze({
  cvSize: "Your CV must be 5 MB or smaller.",
  cvType: "Please choose a PDF or DOCX file.",
  cvEmpty: "Your CV file is empty.",
  duplicate: "You have already applied for this job.",
  closed: "This job is no longer taking applications.",
});

const FIELD_ORDER = ["full_name", "email", "cv"];
const CV_NAME = /\.(pdf|docx)$/i;
// The form's own wording for refusals that are not about one field.
const FORM_MESSAGES = { duplicate_application: MESSAGES.duplicate, conflict: MESSAGES.closed };

// Only saves sending a file the server would refuse; the server checks the content itself.
export function checkCvFile(file) {
  if (!file || !CV_NAME.test(file.name)) {
    return MESSAGES.cvType;
  }
  if (file.size > CV_MAX_BYTES) {
    return MESSAGES.cvSize;
  }
  if (file.size === 0) {
    return MESSAGES.cvEmpty;
  }
  return "";
}

export function formMessage(result) {
  return FORM_MESSAGES[result.data?.code] ?? result.message;
}

export function firstErrorField(errors) {
  return FIELD_ORDER.find((name) => errors[name]) ?? null;
}

// initialState is what the server showed ({ errors, message }); toFormData reads the form,
// so the typed answers are sent exactly as they stand and are never cleared.
export function applyForm(api, initialState, toFormData) {
  return {
    errors: { ...(initialState.errors ?? {}) },
    message: initialState.message ?? "",
    sending: false,
    done: false,

    get errorLinks() {
      return FIELD_ORDER.filter((name) => this.errors[name]).map((name) => ({
        href: `#apply-${name}`,
        text: this.errors[name],
      }));
    },

    get hasErrors() {
      return this.message !== "" || this.errorLinks.length > 0;
    },

    get submitLabel() {
      return this.sending ? "Sending…" : "Apply";
    },

    async submit() {
      if (this.sending) {
        return;
      }
      const cvMessage = checkCvFile(this.$refs.cv.files[0]);
      if (cvMessage) {
        this.showErrors({ cv: cvMessage }, "");
        return;
      }
      this.errors = {};
      this.message = "";
      this.sending = true;
      const form = this.$refs.form;
      const result = await api.post(form.dataset.apiUrl, toFormData(form));
      this.sending = false;
      if (result.ok) {
        this.done = true;
        this.focusLater(() => this.$refs.confirmation);
        return;
      }
      this.showErrors(fieldMessages(result.fields), formMessage(result));
    },

    // Focus goes to the first field in error, or to the summary when no field is named.
    showErrors(errors, message) {
      this.errors = errors;
      this.message = message;
      const first = firstErrorField(errors);
      this.focusLater(() => (first ? this.$refs[first] : this.$refs.summary));
    },

    // After Alpine has shown the element, which cannot take focus while it is hidden.
    focusLater(target) {
      this.$nextTick(() => target()?.focus());
    },
  };
}
