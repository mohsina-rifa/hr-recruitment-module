import { describe, expect, it, vi } from "vitest";
import { loginForm, signOut } from "../../app/static/js/session.js";

function apiAnswering(result) {
  return { post: vi.fn().mockResolvedValue(result) };
}

describe("loginForm (US1.2)", () => {
  it("AC1.2.1 sends the email and password and goes to the role's screen", async () => {
    const api = apiAnswering({ ok: true, status: 200, data: { redirect: "/recruiter/" } });
    const navigate = vi.fn();
    const form = loginForm(api, navigate);
    form.email = "tanvir@acme.example";
    form.password = "secret";

    await form.submit();

    expect(api.post).toHaveBeenCalledWith("/api/v1/auth/login", {
      email: "tanvir@acme.example",
      password: "secret",
    });
    expect(navigate).toHaveBeenCalledWith("/recruiter/");
  });

  it("AC1.2.3 shows the general message and keeps the email", async () => {
    const message = "The email or password is not correct.";
    const navigate = vi.fn();
    const form = loginForm(apiAnswering({ ok: false, status: 401, fields: {}, message }), navigate);
    form.email = "tanvir@acme.example";

    await form.submit();

    expect(form.message).toBe(message);
    expect(form.email).toBe("tanvir@acme.example");
    expect(form.sending).toBe(false);
    expect(navigate).not.toHaveBeenCalled();
  });

  it("shows field messages for missing answers", async () => {
    const result = {
      ok: false,
      status: 422,
      fields: { email: ["This field may not be blank."] },
      message: "Some fields are invalid.",
    };
    const form = loginForm(apiAnswering(result), vi.fn());

    await form.submit();

    expect(form.errors).toEqual({ email: "This field may not be blank." });
  });
});

describe("signOut (AC1.2.6)", () => {
  it("goes to the sign-in page after signing out", async () => {
    const navigate = vi.fn();

    await signOut(apiAnswering({ ok: true, status: 204 }), navigate).submit();

    expect(navigate).toHaveBeenCalledWith("/login");
  });

  it("also goes to the sign-in page when the session had already ended", async () => {
    const navigate = vi.fn();

    await signOut(apiAnswering({ ok: false, status: 401, message: "Sign in." }), navigate).submit();

    expect(navigate).toHaveBeenCalledWith("/login");
  });

  it("stays and explains when signing out was refused", async () => {
    const navigate = vi.fn();
    const button = signOut(apiAnswering({ ok: false, status: 403, message: "Reload." }), navigate);

    await button.submit();

    expect(navigate).not.toHaveBeenCalled();
    expect(button.message).toBe("Reload.");
  });
});
