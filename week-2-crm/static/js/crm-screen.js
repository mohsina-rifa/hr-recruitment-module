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

/** Register both controllers with an Alpine instance (CSP build: Alpine.data). */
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
}
