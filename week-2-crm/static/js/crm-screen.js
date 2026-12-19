/*
 * Screen behaviour for the login page and the sign-out control (US1.2, US1.5).
 *
 * The server makes every access decision (BR1.5). The screen only sends the request,
 * shows the server's message and moves to the next page. Both controllers are plain
 * objects so the Alpine.js CSP build can use them: it allows property access and calls
 * only, so no inline expressions are needed in the templates.
 */

export const LOGIN_API = "/api/auth/login";
export const LOGOUT_API = "/api/auth/logout";
export const LEADS_API = "/api/leads";
export const MISSING_CREDENTIALS_MESSAGE = "Enter your email and password.";
export const CHECK_FIELDS_MESSAGE = "Check the fields below and try again.";
export const GENERIC_ERROR_MESSAGE = "Something went wrong. Please try again.";

/** Read the CSRF token from the hidden form field that the template renders. */
export function csrfTokenFrom(doc) {
  const field = doc.querySelector('input[name="csrfmiddlewaretoken"]');
  return field ? field.value : "";
}

async function postJson(fetchImpl, url, payload, csrfToken) {
  const headers = { Accept: "application/json", "X-CSRFToken": csrfToken };
  const options = { method: "POST", headers, credentials: "same-origin" };
  if (payload !== undefined) {
    headers["Content-Type"] = "application/json";
    options.body = JSON.stringify(payload);
  }
  const response = await fetchImpl(url, options);
  let body = null;
  if (response.status !== 204) {
    try {
      body = await response.json();
    } catch {
      body = null;
    }
  }
  return { status: response.status, body };
}

function serverMessage(body, fallback) {
  return body && body.error && typeof body.error.message === "string"
    ? body.error.message
    : fallback;
}

/**
 * Login form controller. Both a wrong password and an unknown email show the same
 * server message, so the screen gives no hint which one was wrong (security-design S1.2).
 */
export function createLoginController({ fetchImpl, csrfToken, onSignedIn }) {
  return {
    email: "",
    password: "",
    error: "",
    fieldErrors: {},
    busy: false,

    async submit() {
      this.error = "";
      this.fieldErrors = {};
      if (!this.email.trim() || !this.password) {
        this.error = MISSING_CREDENTIALS_MESSAGE;
        return;
      }
      this.busy = true;
      try {
        const result = await postJson(
          fetchImpl,
          LOGIN_API,
          { email: this.email, password: this.password },
          csrfToken,
        );
        if (result.status === 200) {
          this.password = "";
          onSignedIn();
          return;
        }
        if (result.status === 422) {
          this.fieldErrors = (result.body && result.body.error && result.body.error.fields) || {};
          this.error = CHECK_FIELDS_MESSAGE;
          return;
        }
        this.error = serverMessage(result.body, GENERIC_ERROR_MESSAGE);
      } catch {
        this.error = GENERIC_ERROR_MESSAGE;
      } finally {
        this.busy = false;
      }
    },
  };
}

/** Sign-out control. A 401 means the session already ended, so the screen goes on anyway. */
export function createLogoutController({ fetchImpl, csrfToken, onSignedOut }) {
  return {
    busy: false,
    error: "",

    async signOut() {
      this.error = "";
      this.busy = true;
      try {
        const result = await postJson(fetchImpl, LOGOUT_API, undefined, csrfToken);
        if (result.status === 204 || result.status === 401) {
          onSignedOut();
          return;
        }
        this.error = serverMessage(result.body, GENERIC_ERROR_MESSAGE);
      } catch {
        this.error = GENERIC_ERROR_MESSAGE;
      } finally {
        this.busy = false;
      }
    },
  };
}

/** The owner choice is a select, so "" means nothing chosen and anything else is a user id. */
function assigneeFrom(value) {
  return value === "" || value === null ? null : Number(value);
}

/**
 * Lead create form (US2.1). A 422 names each bad field and the screen shows each message
 * beside its field. The server still refuses a salesperson (BR2.1); the form is only not offered.
 */
export function createLeadCreateController({ fetchImpl, csrfToken, onCreated }) {
  return {
    name: "",
    assignee: "",
    error: "",
    fieldErrors: {},
    busy: false,

    async submit() {
      this.error = "";
      this.fieldErrors = {};
      this.busy = true;
      try {
        const result = await postJson(
          fetchImpl,
          LEADS_API,
          { name: this.name, assignee: assigneeFrom(this.assignee) },
          csrfToken,
        );
        if (result.status === 201) {
          onCreated(result.body);
          return;
        }
        if (result.status === 422) {
          this.fieldErrors = (result.body && result.body.error && result.body.error.fields) || {};
          this.error = CHECK_FIELDS_MESSAGE;
          return;
        }
        this.error = serverMessage(result.body, GENERIC_ERROR_MESSAGE);
      } catch {
        this.error = GENERIC_ERROR_MESSAGE;
      } finally {
        this.busy = false;
      }
    },
  };
}

/** Reassign control on the lead detail (US2.3). On success the screen shows the new owner. */
export function createReassignController({ fetchImpl, csrfToken, leadId, onReassigned }) {
  return {
    assignee: "",
    message: "",
    error: "",
    fieldErrors: {},
    busy: false,

    async submit() {
      this.error = "";
      this.message = "";
      this.fieldErrors = {};
      this.busy = true;
      try {
        const result = await postJson(
          fetchImpl,
          `${LEADS_API}/${leadId}/reassign`,
          { assignee: assigneeFrom(this.assignee) },
          csrfToken,
        );
        if (result.status === 200) {
          onReassigned(result.body);
          this.message = `Lead reassigned to ${result.body.owner_name}.`;
          this.assignee = "";
          return;
        }
        if (result.status === 422) {
          this.fieldErrors = (result.body && result.body.error && result.body.error.fields) || {};
          this.error = CHECK_FIELDS_MESSAGE;
          return;
        }
        this.error = serverMessage(result.body, GENERIC_ERROR_MESSAGE);
      } catch {
        this.error = GENERIC_ERROR_MESSAGE;
      } finally {
        this.busy = false;
      }
    },
  };
}

export const FOLLOW_UP_API = "/api/follow-ups";

/**
 * Plan form on the lead detail (US3.1 to US3.3). A 201 reloads the page so the list shows the
 * new row; a 422 names each bad field beside it; a 409 shows the server's clash message.
 */
export function createFollowUpPlanController({ fetchImpl, csrfToken, leadId, onPlanned }) {
  return {
    kind: "CALL",
    scheduled_date: "",
    start_time: "",
    note: "",
    error: "",
    fieldErrors: {},
    timeError: "",
    busy: false,

    async submit() {
      this.error = "";
      this.fieldErrors = {};
      this.timeError = "";
      this.busy = true;
      try {
        const result = await postJson(
          fetchImpl,
          `${LEADS_API}/${leadId}/follow-ups`,
          {
            kind: this.kind,
            scheduled_date: this.scheduled_date,
            start_time: this.start_time,
            note: this.note,
          },
          csrfToken,
        );
        if (result.status === 201) {
          onPlanned(result.body);
          return;
        }
        if (result.status === 422) {
          this.fieldErrors = (result.body && result.body.error && result.body.error.fields) || {};
          this.timeError = timeErrorFrom(this.fieldErrors);
          this.error = CHECK_FIELDS_MESSAGE;
          return;
        }
        this.error = serverMessage(result.body, GENERIC_ERROR_MESSAGE);
      } catch {
        this.error = GENERIC_ERROR_MESSAGE;
      } finally {
        this.busy = false;
      }
    },
  };
}

/** A past time is named scheduled_at by the server; the screen shows it beside the time field. */
function timeErrorFrom(fields) {
  return fields.start_time || fields.scheduled_at || "";
}

/** The request body each follow-up action sends (contract C3). */
function followUpBody(action, state) {
  if (action === "done") {
    return { outcome: state.outcome };
  }
  if (action === "cancel") {
    return { reason: state.reason };
  }
  return { scheduled_date: state.scheduled_date, start_time: state.start_time };
}

/**
 * Done, cancel and reschedule controls on one Planned row (US3.4, US3.5, US3.7). The form
 * carries its follow-up id and action in data attributes; the server still makes every decision.
 */
export function createFollowUpActionController({ fetchImpl, csrfToken, onChanged }) {
  return {
    outcome: "",
    reason: "",
    scheduled_date: "",
    start_time: "",
    error: "",
    fieldErrors: {},
    timeError: "",
    busy: false,

    async submit(event) {
      const form = event.currentTarget;
      const url = `${FOLLOW_UP_API}/${form.dataset.followUpId}/${form.dataset.action}`;
      const payload = followUpBody(form.dataset.action, this);
      this.error = "";
      this.fieldErrors = {};
      this.timeError = "";
      this.busy = true;
      try {
        const result = await postJson(fetchImpl, url, payload, csrfToken);
        if (result.status === 200) {
          onChanged(result.body);
          return;
        }
        if (result.status === 422) {
          this.fieldErrors = (result.body && result.body.error && result.body.error.fields) || {};
          this.timeError = timeErrorFrom(this.fieldErrors);
          this.error = CHECK_FIELDS_MESSAGE;
          return;
        }
        this.error = serverMessage(result.body, GENERIC_ERROR_MESSAGE);
      } catch {
        this.error = GENERIC_ERROR_MESSAGE;
      } finally {
        this.busy = false;
      }
    },
  };
}

/** Register the controllers with an Alpine instance (CSP build: Alpine.data). */
export function registerCrmComponents(alpine, { fetchImpl, doc, navigate }) {
  alpine.data("loginForm", () =>
    createLoginController({
      fetchImpl,
      csrfToken: csrfTokenFrom(doc),
      onSignedIn: () => navigate("/"),
    }),
  );
  alpine.data("logoutControl", () =>
    createLogoutController({
      fetchImpl,
      csrfToken: csrfTokenFrom(doc),
      onSignedOut: () => navigate("/login/"),
    }),
  );
  alpine.data("leadCreateForm", () =>
    createLeadCreateController({
      fetchImpl,
      csrfToken: csrfTokenFrom(doc),
      onCreated: (lead) => navigate(`/leads/${lead.id}/`),
    }),
  );
  alpine.data("followUpPlan", () =>
    createFollowUpPlanController({
      fetchImpl,
      csrfToken: csrfTokenFrom(doc),
      leadId: doc.querySelector("[data-lead-id]").dataset.leadId,
      onPlanned: () => navigate(doc.location.pathname),
    }),
  );
  alpine.data("followUpActions", () =>
    createFollowUpActionController({
      fetchImpl,
      csrfToken: csrfTokenFrom(doc),
      onChanged: () => navigate(doc.location.pathname),
    }),
  );
  alpine.data("reassignControl", () =>
    createReassignController({
      fetchImpl,
      csrfToken: csrfTokenFrom(doc),
      leadId: doc.querySelector("[data-lead-id]").dataset.leadId,
      onReassigned: (lead) => {
        doc.querySelector("[data-owner-name]").textContent = lead.owner_name;
      },
    }),
  );
}
