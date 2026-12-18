import { describe, expect, it, vi } from "vitest";
import { FILTER_NAMES, LOAD_ERROR, letterPage, offersPage, pageText } from "../../app/static/js/offers-page.js";
import { OFFER, failed, ok } from "./offer-fixtures.js";

function makePage({ search = "", get = ok({ count: 1, page: 1, page_size: 20, results: [OFFER] }), paging } = {}) {
  const api = { get: vi.fn().mockResolvedValue(get) };
  const link = { read: () => search, write: vi.fn() };
  const initial = { rows: [OFFER], paging: paging ?? { count: 1, page: 1, page_size: 20 } };
  return { page: offersPage(api, initial, link), api, link };
}

describe("the Offers page (AC6.7.6, W7)", () => {
  it("starts from the server's rows and the filters in the link", () => {
    const { page } = makePage({ search: "?job=3&status=sent" });

    expect(FILTER_NAMES).toEqual(["job", "status", "page", "page_size"]);
    expect(page.filters).toEqual({ job: "3", status: "sent", page: "", page_size: "" });
    expect(page.rows[0].status_label).toBe("Draft");
    expect(page.rows[0].letter_url).toBe("/offers/11/letter");
    expect(page.pageText).toBe("Page 1, 1 offer");
    expect(pageText({ page: 2, count: 21 })).toBe("Page 2, 21 offers");
  });

  it("keeps the filters in the link and fetches the job's offers", async () => {
    const { page, api, link } = makePage({ search: "?job=3" });
    page.filters.status = "accepted";

    await page.applyFilters();

    expect(link.write).toHaveBeenCalledWith("?job=3&status=accepted");
    expect(api.get).toHaveBeenCalledWith("/api/v1/offers?job=3&status=accepted");
    expect(page.filters.page).toBe("1");
  });

  it("pages with the filters kept, at most to the last page", async () => {
    const results = [OFFER];
    const { page, api } = makePage({
      search: "?job=3&page=2",
      paging: { count: 45, page: 2, page_size: 20 },
      get: ok({ count: 45, page: 3, page_size: 20, results }),
    });

    expect(page.previousUrl).toBe("?job=3&page=1");
    expect(page.nextUrl).toBe("?job=3&page=3");
    expect(page.pageText).toBe("Page 2, 45 offers");
    await page.nextPage();
    expect(api.get).toHaveBeenLastCalledWith("/api/v1/offers?job=3&page=3");
    expect(page.nextUrl).toBe("");
  });

  it("shows Loading offers, then the empty state when nothing matches", async () => {
    const { page, api } = makePage();
    let finish;
    api.get.mockReturnValue(new Promise((resolve) => (finish = resolve)));

    const loading = page.load();
    expect(page.loading).toBe(true);
    finish(ok({ count: 0, page: 1, page_size: 20, results: [] }));
    await loading;

    expect(page.isEmpty).toBe(true);
    expect(page.pageText).toBe("Page 1, 0 offers");
  });

  it("shows a plain error, or names the bad filter on 422", async () => {
    const broken = makePage({ get: failed(500) });
    await broken.page.load();
    expect(broken.page.loadError).toBe(LOAD_ERROR);
    expect(broken.page.isEmpty).toBe(false);

    const bad = makePage({ get: failed(422, { status: ["Choose one of the six offer statuses."] }) });
    await bad.page.load();
    expect(bad.page.loadError).toBe("Choose one of the six offer statuses.");
  });

  it("starts empty when the server sent no data", () => {
    const page = offersPage({ get: vi.fn() }, {}, { read: () => "", write: vi.fn() });

    expect(page.rows).toEqual([]);
    expect(page.paging).toEqual({ count: 0, page: 1, page_size: 20 });
  });
});

describe("the letter page (AC6.8.2)", () => {
  it("prints through the browser", () => {
    const print = vi.fn();

    letterPage(print).print();

    expect(print).toHaveBeenCalledOnce();
  });
});
