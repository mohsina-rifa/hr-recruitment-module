import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { describe, expect, it, vi } from "vitest";
import {
  CHECK_FIELDS_MESSAGE,
  GENERIC_ERROR_MESSAGE,
  MISSING_CREDENTIALS_MESSAGE,
  createLoginController,
  createLogoutController,
  csrfTokenFrom,
  registerCrmComponents,
} from "../../static/js/crm-screen.js";

const loginTemplate = readFileSync(
  fileURLToPath(new URL("../../templates/accounts/login.html", import.meta.url)),
  "utf8",
);

function jsonResponse(status, body) {
  return new Response(body === undefined ? null : JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function filledLogin(fetchImpl, onSignedIn = vi.fn()) {
  const controller = createLoginController({ fetchImpl, csrfToken: "tok-1", onSignedIn });
  controller.email = "manager@example.test";
  controller.password = "some-password";
  return { controller, onSignedIn };
}

describe("login form labels", () => {
  it("login form has plain labels for each input", () => {
    const inputs = [...loginTemplate.matchAll(/<input id="([^"]+)"/g)].map((m) => m[1]);
    expect(inputs.length).toBeGreaterThan(0);
    for (const id of inputs) {
      const label = loginTemplate.match(new RegExp(`<label for="${id}">([^<]+)</label>`));
      expect(label, `label for ${id}`).not.toBeNull();
      expect(label[1].trim().length).toBeGreaterThan(0);
    }
  });

  it("login form has no decorative images or icons", () => {
    expect(loginTemplate).not.toMatch(/<img\b/i);
    expect(loginTemplate).not.toMatch(/<svg\b/i);
  });
});

describe("login controller", () => {
  it("successful login moves to the main layout", async () => {
    const fetchImpl = vi.fn(async () => jsonResponse(200, { id: 1, role: "MANAGER" }));
    const { controller, onSignedIn } = filledLogin(fetchImpl);

    await controller.submit();

    expect(onSignedIn).toHaveBeenCalledTimes(1);
    expect(controller.error).toBe("");
  });

  it("sends the CSRF token and the credentials as JSON", async () => {
    const fetchImpl = vi.fn(async () => jsonResponse(200, { id: 1 }));
    const { controller } = filledLogin(fetchImpl);

    await controller.submit();

    const [url, options] = fetchImpl.mock.calls[0];
    expect(url).toBe("/api/auth/login");
    expect(options.headers["X-CSRFToken"]).toBe("tok-1");
    expect(JSON.parse(options.body)).toEqual({
      email: "manager@example.test",
      password: "some-password",
    });
  });

  it("wrong password shows the same message as an unknown email", async () => {
    const message = "Email or password is not correct.";
    const wrongPassword = filledLogin(
      vi.fn(async () => jsonResponse(401, { error: { code: "unauthorized", message } })),
    );
    const unknownEmail = filledLogin(
      vi.fn(async () => jsonResponse(401, { error: { code: "unauthorized", message } })),
    );

    await wrongPassword.controller.submit();
    await unknownEmail.controller.submit();

    expect(wrongPassword.controller.error).toBe(message);
    expect(unknownEmail.controller.error).toBe(wrongPassword.controller.error);
    expect(wrongPassword.onSignedIn).not.toHaveBeenCalled();
  });

  it("a 422 names each bad field and shows the check message", async () => {
    const fetchImpl = vi.fn(async () =>
      jsonResponse(422, {
        error: {
          code: "validation_error",
          message: "Some fields are not valid.",
          fields: { email: "Enter a valid email address." },
        },
      }),
    );
    const { controller, onSignedIn } = filledLogin(fetchImpl);

    await controller.submit();

    expect(controller.fieldErrors).toEqual({ email: "Enter a valid email address." });
    expect(controller.error).toBe(CHECK_FIELDS_MESSAGE);
    expect(onSignedIn).not.toHaveBeenCalled();
  });

  it("blank credentials are refused on the screen without sending a request", async () => {
    const fetchImpl = vi.fn();
    const controller = createLoginController({ fetchImpl, csrfToken: "t", onSignedIn: vi.fn() });
    controller.email = "   ";
    controller.password = "";

    await controller.submit();

    expect(fetchImpl).not.toHaveBeenCalled();
    expect(controller.error).toBe(MISSING_CREDENTIALS_MESSAGE);
  });

  it("a network failure shows a generic message", async () => {
    const fetchImpl = vi.fn(async () => {
      throw new TypeError("network down");
    });
    const { controller, onSignedIn } = filledLogin(fetchImpl);

    await controller.submit();

    expect(controller.error).toBe(GENERIC_ERROR_MESSAGE);
    expect(controller.busy).toBe(false);
    expect(onSignedIn).not.toHaveBeenCalled();
  });
});

describe("sign-out control", () => {
  it("sign-out moves back to the login page", async () => {
    const fetchImpl = vi.fn(async () => jsonResponse(204));
    const onSignedOut = vi.fn();
    const controller = createLogoutController({ fetchImpl, csrfToken: "t", onSignedOut });

    await controller.signOut();

    expect(onSignedOut).toHaveBeenCalledTimes(1);
    expect(fetchImpl.mock.calls[0][0]).toBe("/api/auth/logout");
  });

  it("a 401 on sign-out still leaves the screen", async () => {
    const fetchImpl = vi.fn(async () =>
      jsonResponse(401, { error: { code: "unauthorized", message: "Sign in is required." } }),
    );
    const onSignedOut = vi.fn();
    const controller = createLogoutController({ fetchImpl, csrfToken: "t", onSignedOut });

    await controller.signOut();

    expect(onSignedOut).toHaveBeenCalledTimes(1);
  });
});

describe("registration with Alpine", () => {
  it("registers both components and navigates on success", async () => {
    const registered = {};
    const alpine = { data: (name, factory) => (registered[name] = factory) };
    const navigate = vi.fn();
    const doc = { querySelector: () => ({ value: "csrf-from-form" }) };
    const fetchImpl = vi.fn(async () => jsonResponse(200, { id: 1 }));

    registerCrmComponents(alpine, { fetchImpl, doc, navigate });
    const login = registered.loginForm();
    login.email = "a@example.test";
    login.password = "pw";
    await login.submit();

    expect(navigate).toHaveBeenCalledWith("/");
    expect(fetchImpl.mock.calls[0][1].headers["X-CSRFToken"]).toBe("csrf-from-form");
    expect(Object.keys(registered)).toEqual([
      "loginForm",
      "logoutControl",
      "leadCreateForm",
      "followUpPlan",
      "followUpActions",
      "reassignControl",
    ]);
  });

  it("reads an empty token when the form has no CSRF field", () => {
    expect(csrfTokenFrom({ querySelector: () => null })).toBe("");
  });
});
