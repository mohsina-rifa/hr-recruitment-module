// Shared data and fakes for the offer tests: one offer as the API answers it, answers and
// refusals in api.js's shape, and a clicked button.
import { vi } from "vitest";

export const OFFER = Object.freeze({
  id: 11,
  application: {
    id: 7,
    name: "নুসরাত জাহান",
    step: "offer",
    job: { id: 3, title: "Backend Developer" },
  },
  salary: 50000,
  employment_type: "permanent",
  status: "draft",
  expires_on: null,
  sent_at: null,
  responded_at: null,
  withdrawn_at: null,
  snapshot_differs: true,
  warnings: [{ field: "salary", applied: "40,000–60,000", now: "45,000–65,000" }],
  clauses: [{ id: 1, title: "Working hours", body: "Sunday to Thursday.", position: 1 }],
  created_at: "2026-06-14T04:00:00Z",
});

export const AT_OFFER = Object.freeze({
  id: 7,
  full_name: "নুসরাত জাহান",
  job: { id: 3, title: "Backend Developer" },
  step: "offer",
  rejected_from: "",
  created_at: "2026-06-14T04:00:00Z",
  version: 4,
  allowed_moves: [],
});

export function ok(data, status = 200) {
  return { ok: true, status, data, fields: {}, message: "" };
}

export function failed(status, fields = {}, message = "Refused.") {
  return { ok: false, status, data: {}, fields, message };
}

export function offerPage(results) {
  return { count: results.length, page: 1, page_size: 100, results };
}

export function clickOn(id) {
  return { currentTarget: { dataset: { id: String(id) }, focus: vi.fn() } };
}
