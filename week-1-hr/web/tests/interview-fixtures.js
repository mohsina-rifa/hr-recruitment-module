// Shared data and fakes for the interview tests: one booking as the API answers it (times
// in UTC; Dhaka is UTC+6), the interviewer list, the API answers and a clicked button.
import { vi } from "vitest";

// Monday 15 June 2026, 10:00 to 11:00 in Dhaka.
export const INTERVIEW = Object.freeze({
  id: 5,
  application: { id: 7, name: "নুসরাত জাহান", job: { id: 3, title: "Backend Developer" } },
  interviewer: { id: 2, name: "Farhana Islam" },
  starts_at: "2026-06-15T04:00:00Z",
  ends_at: "2026-06-15T05:00:00Z",
  status: "scheduled",
  note: "",
  cancel_reason: "",
  completed_at: null,
  cancelled_at: null,
  created_at: "2026-06-14T04:00:00Z",
});
export const INTERVIEWERS = { results: [{ id: 2, name: "Farhana Islam" }, { id: 4, name: "রাকিব হাসান" }] };
// 10:30 on the day of the interview, before it ends, and 11:00, when it has ended.
export const BEFORE_END = new Date("2026-06-15T04:30:00Z");
export const AT_END = new Date("2026-06-15T05:00:00Z");

export function answer(data, status = 200) {
  return { ok: true, status, data, fields: {}, message: "" };
}

export function refusal(status, fields = {}, message = "Refused.") {
  return { ok: false, status, data: {}, fields, message };
}

export function page(results, extra = {}) {
  return { count: results.length, page: 1, page_size: 20, results, ...extra };
}

// A fake api.js client: `get` answers by path start, so the interviewer list and a page of
// interviews can both be fetched by one panel.
export function fakeApi({ list = answer(page([INTERVIEW])), users = answer(INTERVIEWERS), post, patch } = {}) {
  return {
    get: vi.fn((url) => Promise.resolve(url.startsWith("/api/v1/users") ? users : list)),
    post: vi.fn().mockResolvedValue(post ?? answer(INTERVIEW)),
    patch: vi.fn().mockResolvedValue(patch ?? answer(INTERVIEW)),
  };
}

export function fakeLink(search = "") {
  return { read: () => search, write: vi.fn() };
}

export function clickOn(id) {
  return { currentTarget: { dataset: { id: String(id) }, focus: vi.fn() } };
}

// A promise the test releases, to hold an answer while the loading state is checked.
export function deferred() {
  let release = () => {};
  const promise = new Promise((resolve) => {
    release = resolve;
  });
  return { promise, release };
}
