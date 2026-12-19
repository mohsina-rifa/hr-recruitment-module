import { readFileSync } from "node:fs";
import { fileURLToPath } from "node:url";
import { describe, expect, it, vi } from "vitest";
import {
  CHECK_FIELDS_MESSAGE,
  GENERIC_ERROR_MESSAGE,
  createLeadCreateController,
  createReassignController,
  registerCrmComponents,
} from "../../static/js/crm-screen.js";

function readTemplate(path) {
  return readFileSync(fileURLToPath(new URL(`../../templates/${path}`, import.meta.url)), "utf8");
}

function jsonResponse(status, body) {
  return new Response(JSON.stringify(body), {
    status,
    headers: { "Content-Type": "application/json" },
  });
}

function validation(fields) {
  return jsonResponse(422, {
    error: { code: "validation_error", message: "Some fields are not valid.", fields },
  });
}

describe("lead create form", () => {
  it("the create form names the bad field from a 422", async () => {
    const fetchImpl = vi.fn(async () => validation({ assignee: "Choose a salesperson." }));
    const controller = createLeadCreateController({ fetchImpl, csrfToken: "t", onCreated: vi.fn() });
    controller.name = "Acme";

    await controller.submit();

    expect(controller.fieldErrors).toEqual({ assignee: "Choose a salesperson." });
    expect(controller.error).toBe(CHECK_FIELDS_MESSAGE);
    expect(controller.busy).toBe(false);
  });

  it("sends the name, the chosen owner as a number and the CSRF token", async () => {
    const fetchImpl = vi.fn(async () => jsonResponse(201, { id: 5 }));
    const onCreated = vi.fn();
    const controller = createLeadCreateController({ fetchImpl, csrfToken: "tok", onCreated });
    controller.name = "নমুনা";
    controller.assignee = "3";

    await controller.submit();

    const [url, options] = fetchImpl.mock.calls[0];
    expect(url).toBe("/api/leads");
    expect(options.headers["X-CSRFToken"]).toBe("tok");
    expect(JSON.parse(options.body)).toEqual({ name: "নমুনা", assignee: 3 });
    expect(onCreated).toHaveBeenCalledWith({ id: 5 });
  });

  it("an owner that is not chosen is sent as null so the server names assignee", async () => {
    const fetchImpl = vi.fn(async () => validation({ assignee: "This field is required." }));
    const controller = createLeadCreateController({ fetchImpl, csrfToken: "t", onCreated: vi.fn() });
    controller.name = "Acme";

    await controller.submit();

    expect(JSON.parse(fetchImpl.mock.calls[0][1].body).assignee).toBeNull();
  });

  it("a 403 shows the server message and creates nothing", async () => {
    const fetchImpl = vi.fn(async () =>
      jsonResponse(403, { error: { code: "forbidden", message: "Your role is not allowed to do this." } }),
    );
    const onCreated = vi.fn();
    const controller = createLeadCreateController({ fetchImpl, csrfToken: "t", onCreated });

    await controller.submit();

    expect(controller.error).toBe("Your role is not allowed to do this.");
    expect(onCreated).not.toHaveBeenCalled();
  });

  it("a network failure shows a generic message", async () => {
    const fetchImpl = vi.fn(async () => {
      throw new TypeError("network down");
    });
    const controller = createLeadCreateController({ fetchImpl, csrfToken: "t", onCreated: vi.fn() });

    await controller.submit();

    expect(controller.error).toBe(GENERIC_ERROR_MESSAGE);
    expect(controller.busy).toBe(false);
  });
});

describe("reassign control", () => {
  it("the reassign control shows the new owner", async () => {
    const fetchImpl = vi.fn(async () => jsonResponse(200, { id: 9, owner_name: "Fake Salesperson Two" }));
    const onReassigned = vi.fn();
    const controller = createReassignController({ fetchImpl, csrfToken: "t", leadId: "9", onReassigned });
    controller.assignee = "4";

    await controller.submit();

    expect(fetchImpl.mock.calls[0][0]).toBe("/api/leads/9/reassign");
    expect(JSON.parse(fetchImpl.mock.calls[0][1].body)).toEqual({ assignee: 4 });
    expect(onReassigned).toHaveBeenCalledWith({ id: 9, owner_name: "Fake Salesperson Two" });
    expect(controller.message).toBe("Lead reassigned to Fake Salesperson Two.");
  });

  it("reassignment to the current owner shows the error beside the owner field", async () => {
    const fetchImpl = vi.fn(async () =>
      validation({ assignee: "The lead already belongs to this salesperson." }),
    );
    const onReassigned = vi.fn();
    const controller = createReassignController({ fetchImpl, csrfToken: "t", leadId: "9", onReassigned });
    controller.assignee = "3";

    await controller.submit();

    expect(controller.fieldErrors.assignee).toBe("The lead already belongs to this salesperson.");
    expect(controller.message).toBe("");
    expect(onReassigned).not.toHaveBeenCalled();
  });

  it("a 404 or a network failure shows a message and keeps the page as it was", async () => {
    const missing = createReassignController({
      fetchImpl: vi.fn(async () => jsonResponse(404, { error: { code: "not_found", message: "Not found." } })),
      csrfToken: "t",
      leadId: "9",
      onReassigned: vi.fn(),
    });
    await missing.submit();
    expect(missing.error).toBe("Not found.");

    const offline = createReassignController({
      fetchImpl: vi.fn(async () => {
        throw new TypeError("network down");
      }),
      csrfToken: "t",
      leadId: "9",
      onReassigned: vi.fn(),
    });
    await offline.submit();
    expect(offline.error).toBe(GENERIC_ERROR_MESSAGE);
  });
});

describe("registration of the lead components", () => {
  it("builds both controllers from the page and shows the new owner in the page", async () => {
    const registered = {};
    const alpine = { data: (name, factory) => (registered[name] = factory) };
    const ownerElement = { textContent: "Fake Salesperson One" };
    const doc = {
      querySelector: (selector) => {
        if (selector.includes("csrf")) return { value: "csrf-from-form" };
        if (selector === "[data-lead-id]") return { dataset: { leadId: "12" } };
        return ownerElement;
      },
    };
    const navigate = vi.fn();
    const fetchImpl = vi.fn(async (url) =>
      url === "/api/leads"
        ? jsonResponse(201, { id: 12 })
        : jsonResponse(200, { id: 12, owner_name: "Fake Salesperson Two" }),
    );
    registerCrmComponents(alpine, { fetchImpl, doc, navigate });

    const create = registered.leadCreateForm();
    create.name = "Acme";
    create.assignee = "2";
    await create.submit();
    expect(navigate).toHaveBeenCalledWith("/leads/12/");

    const reassign = registered.reassignControl();
    reassign.assignee = "3";
    await reassign.submit();
    expect(ownerElement.textContent).toBe("Fake Salesperson Two");
    expect(fetchImpl.mock.calls[1][0]).toBe("/api/leads/12/reassign");
  });
});

describe("lead templates", () => {
  it("a salesperson page has no create form", () => {
    const nav = readTemplate("partials/header.html");
    const list = readTemplate("leads/list.html");
    expect(nav).toMatch(/{% if user\.is_manager %}[\s\S]*nav-create-lead[\s\S]*{% endif %}/);
    expect(list).toMatch(/{% if user\.is_manager %}[\s\S]*create-lead-link[\s\S]*{% endif %}/);
    expect(list).not.toContain('x-data="leadCreateForm"');
  });

  it("the create form and the reassign control have plain labels and test ids", () => {
    for (const path of ["leads/create.html", "leads/detail.html"]) {
      const template = readTemplate(path);
      const ids = [...template.matchAll(/<(?:input|select) id="([^"]+)"/g)].map((m) => m[1]);
      expect(ids.length).toBeGreaterThan(0);
      for (const id of ids) {
        expect(template).toMatch(new RegExp(`<label for="${id}">[^<]+</label>`));
      }
      expect(template).toContain("data-testid=");
    }
  });
});
