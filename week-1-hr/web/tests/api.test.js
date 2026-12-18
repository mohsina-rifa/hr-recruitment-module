import { describe, expect, it, vi } from "vitest";
import {
  createApiClient,
  fieldMessages,
  readCsrfToken,
  toResult,
} from "../../app/static/js/api.js";

function jsonResponse(status, body) {
  return { status, json: vi.fn().mockResolvedValue(body) };
}

describe("readCsrfToken", () => {
  it("reads the csrftoken cookie among others", () => {
    expect(readCsrfToken("theme=dark; csrftoken=abc%3D123; other=1")).toBe("abc=123");
  });

  it("answers an empty token when the cookie is missing", () => {
    expect(readCsrfToken("theme=dark")).toBe("");
  });
});

describe("toResult", () => {
  it("passes a success through with no fields or message", () => {
    expect(toResult(201, { id: 1 })).toEqual({
      ok: true,
      status: 201,
      data: { id: 1 },
      fields: {},
      message: "",
    });
  });

  it("takes fields and message from the shared error body", () => {
    const result = toResult(422, { message: "Some fields are invalid.", fields: { title: ["x"] } });

    expect(result).toMatchObject({ ok: false, status: 422, fields: { title: ["x"] } });
    expect(result.message).toBe("Some fields are invalid.");
  });

  it("gives a general message when the answer had no body", () => {
    expect(toResult(500, null).message).toBe("Something went wrong. Please try again.");
  });
});

describe("fieldMessages", () => {
  it("turns each list of messages into one line and keeps plain strings", () => {
    expect(fieldMessages({ title: ["A.", "B."], deadline: "C." })).toEqual({
      title: "A. B.",
      deadline: "C.",
    });
  });
});

describe("createApiClient", () => {
  it("posts JSON with the CSRF header and same-origin cookies", async () => {
    const fetchFn = vi.fn().mockResolvedValue(jsonResponse(201, { id: 9 }));
    const api = createApiClient(fetchFn, () => "csrftoken=tok");

    const result = await api.post("/api/v1/jobs", { title: "x" });

    expect(result).toMatchObject({ ok: true, status: 201, data: { id: 9 } });
    const [url, init] = fetchFn.mock.calls[0];
    expect(url).toBe("/api/v1/jobs");
    expect(init).toMatchObject({ method: "POST", credentials: "same-origin" });
    expect(init.headers).toMatchObject({
      "X-CSRFToken": "tok",
      "Content-Type": "application/json",
    });
    expect(init.body).toBe('{"title":"x"}');
  });

  it("sends no body or content type when there is nothing to send", async () => {
    const fetchFn = vi.fn().mockResolvedValue({ status: 204, json: vi.fn() });
    const api = createApiClient(fetchFn, () => "");

    const result = await api.post("/api/v1/auth/logout");

    expect(result.ok).toBe(true);
    expect(fetchFn.mock.calls[0][1].body).toBeUndefined();
    expect(fetchFn.mock.calls[0][1].headers["Content-Type"]).toBeUndefined();
  });

  it("uses PATCH for edits", async () => {
    const fetchFn = vi.fn().mockResolvedValue(jsonResponse(200, {}));

    await createApiClient(fetchFn, () => "").patch("/api/v1/jobs/1", { title: "y" });

    expect(fetchFn.mock.calls[0][1].method).toBe("PATCH");
  });

  it("uses GET with no body for reads", async () => {
    const fetchFn = vi.fn().mockResolvedValue(jsonResponse(200, { count: 0 }));

    const result = await createApiClient(fetchFn, () => "").get("/api/v1/applications");

    expect(fetchFn.mock.calls[0][1].method).toBe("GET");
    expect(fetchFn.mock.calls[0][1].body).toBeUndefined();
    expect(result.data).toEqual({ count: 0 });
  });

  it("reports an unreachable server instead of throwing", async () => {
    const api = createApiClient(vi.fn().mockRejectedValue(new TypeError("offline")), () => "");

    const result = await api.post("/api/v1/jobs", {});

    expect(result).toMatchObject({ ok: false, status: 0 });
    expect(result.message).toMatch(/could not be reached/);
  });

  it("copes with an error answer whose body is not JSON", async () => {
    const response = { status: 502, json: vi.fn().mockRejectedValue(new SyntaxError("html")) };
    const api = createApiClient(vi.fn().mockResolvedValue(response), () => "");

    const result = await api.post("/api/v1/jobs", {});

    expect(result).toMatchObject({ ok: false, status: 502, fields: {} });
  });
});
