import { describe, expect, it, vi } from "vitest";
import { createApiClient } from "../../app/static/js/api.js";
import {
  CV_MAX_BYTES,
  MESSAGES,
  applyForm,
  checkCvFile,
  firstErrorField,
  formMessage,
} from "../../app/static/js/apply-form.js";

const API_URL = "/api/v1/public/jobs/7/applications";

function focusable() {
  return { focus: vi.fn() };
}

// The form as Alpine would give it: refs to the elements and $nextTick running at once.
function mountForm(api, file, initialState = {}) {
  const form = applyForm(api, initialState, (element) => ({ sentFrom: element }));
  form.$refs = {
    form: { dataset: { apiUrl: API_URL } },
    cv: { ...focusable(), files: file ? [file] : [] },
    full_name: focusable(),
    email: focusable(),
    summary: focusable(),
    confirmation: focusable(),
  };
  form.$nextTick = (callback) => callback();
  return form;
}

function apiAnswering(result) {
  return { post: vi.fn().mockResolvedValue(result) };
}

const PDF = { name: "cv.pdf", size: 2048 };

describe("checkCvFile (BR5.1)", () => {
  it("AC3.4.1 refuses a 6 MB file for its size", () => {
    expect(checkCvFile({ name: "cv.pdf", size: 6 * 1024 * 1024 })).toBe(MESSAGES.cvSize);
  });

  it("AC3.4.2 asks for PDF or DOCX when a .jpg is chosen", () => {
    expect(checkCvFile({ name: "photo.jpg", size: 1000 })).toBe(MESSAGES.cvType);
  });

  it("accepts exactly 5 MB and a .DOCX name in capitals", () => {
    expect(checkCvFile({ name: "CV.DOCX", size: CV_MAX_BYTES })).toBe("");
  });

  it("refuses one byte over 5 MB, an empty file and no file", () => {
    expect(checkCvFile({ name: "cv.pdf", size: CV_MAX_BYTES + 1 })).toBe(MESSAGES.cvSize);
    expect(checkCvFile({ name: "cv.pdf", size: 0 })).toBe(MESSAGES.cvEmpty);
    expect(checkCvFile(undefined)).toBe(MESSAGES.cvType);
  });
});

describe("applyForm", () => {
  it("AC3.4.1 shows the size message beside the CV field, focuses it and sends nothing", async () => {
    const api = apiAnswering({ ok: true });
    const form = mountForm(api, { name: "cv.pdf", size: 6 * 1024 * 1024 });

    await form.submit();

    expect(api.post).not.toHaveBeenCalled();
    expect(form.errors).toEqual({ cv: MESSAGES.cvSize });
    expect(form.$refs.cv.focus).toHaveBeenCalled();
    expect(form.errorLinks).toEqual([{ href: "#apply-cv", text: MESSAGES.cvSize }]);
    expect(form.hasErrors).toBe(true);
  });

  it("AC3.4.7 shows a sending state while waiting and ignores a second press", async () => {
    let answer;
    const api = { post: vi.fn(() => new Promise((resolve) => (answer = resolve))) };
    const form = mountForm(api, PDF);

    const first = form.submit();
    expect(form.sending).toBe(true);
    expect(form.submitLabel).toBe("Sending…");
    await form.submit();
    expect(api.post).toHaveBeenCalledTimes(1);

    answer({ ok: true, status: 201, data: { id: 1 } });
    await first;
    expect(form.sending).toBe(false);
    expect(form.submitLabel).toBe("Apply");
  });

  it("AC3.4.6 sends the form to the API and shows the confirmation on 201", async () => {
    const api = apiAnswering({ ok: true, status: 201, data: { id: 3, step: "applied" } });
    const form = mountForm(api, PDF);

    await form.submit();

    expect(api.post).toHaveBeenCalledWith(API_URL, { sentFrom: form.$refs.form });
    expect(form.done).toBe(true);
    expect(form.$refs.confirmation.focus).toHaveBeenCalled();
  });

  it("AC3.4.3 and AC3.4.5 puts a 422 message beside its field and focuses the first in error", async () => {
    const api = apiAnswering({
      ok: false,
      status: 422,
      data: { code: "validation_error" },
      fields: { cv: [MESSAGES.cvType], email: ["Enter a valid email address."] },
      message: "Some fields are invalid.",
    });
    const form = mountForm(api, PDF);

    await form.submit();

    expect(form.errors).toEqual({ cv: MESSAGES.cvType, email: "Enter a valid email address." });
    expect(form.message).toBe("Some fields are invalid.");
    expect(form.$refs.email.focus).toHaveBeenCalled();
    expect(form.$refs.cv.focus).not.toHaveBeenCalled();
    expect(form.done).toBe(false);
  });

  it("AC3.4.4 says the person has already applied on a 409 duplicate and focuses the summary", async () => {
    const api = apiAnswering({
      ok: false,
      status: 409,
      data: { code: "duplicate_application" },
      fields: {},
      message: "You have already applied.",
    });
    const form = mountForm(api, PDF);

    await form.submit();

    expect(form.message).toBe(MESSAGES.duplicate);
    expect(form.errors).toEqual({});
    expect(form.$refs.summary.focus).toHaveBeenCalled();
  });

  it("starts from the messages the server showed and clears them on the next send", async () => {
    const form = mountForm(apiAnswering({ ok: true }), PDF, {
      errors: { full_name: "Enter your full name (up to 150 characters)." },
      message: "Some fields are invalid.",
    });
    expect(form.hasErrors).toBe(true);

    await form.submit();

    expect(form.errors).toEqual({});
    expect(form.message).toBe("");
    expect(form.hasErrors).toBe(false);
  });
});

describe("formMessage and firstErrorField", () => {
  it("uses the form's wording for a closed job and the server's otherwise", () => {
    expect(formMessage({ data: { code: "conflict" }, message: "x" })).toBe(MESSAGES.closed);
    expect(formMessage({ data: null, message: "Server unreachable." })).toBe("Server unreachable.");
  });

  it("follows the form's field order", () => {
    expect(firstErrorField({ cv: "a", full_name: "b" })).toBe("full_name");
    expect(firstErrorField({})).toBeNull();
  });
});

describe("createApiClient with a form body", () => {
  it("sends FormData as it is, leaving the multipart Content-Type to the browser", async () => {
    const fetchFn = vi.fn().mockResolvedValue({ status: 201, json: async () => ({ id: 1 }) });
    const api = createApiClient(fetchFn, () => "csrftoken=tok");
    const body = new FormData();
    body.append("full_name", "নুসরাত জাহান");

    await api.post(API_URL, body);

    const [, init] = fetchFn.mock.calls[0];
    expect(init.body).toBe(body);
    expect(init.headers["X-CSRFToken"]).toBe("tok");
    expect(init.headers["Content-Type"]).toBeUndefined();
  });
});
