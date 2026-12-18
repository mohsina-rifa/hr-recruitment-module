// The recruiter's Offers page: filters and paging kept in the link (W7). The server rendered
// the first page; this script takes over from the same data. Names reach the page through
// x-text only (NFR5.31). Also the letter page's Print button.
import { toOffer } from "./offers-panel.js";
import {
  compose,
  fetchPage,
  listView,
  pageLink,
  pageNavigation,
  readQuery,
  toPaging,
} from "./staff-list.js";

export const FILTER_NAMES = ["job", "status", "page", "page_size"];
export const LOAD_ERROR = "The offers could not be loaded. Please try again.";

export function pageText(paging) {
  return `Page ${paging.page}, ${paging.count} offer${paging.count === 1 ? "" : "s"}`;
}

export function offersPage(api, initial, link) {
  const source = { api, link, path: "/api/v1/offers", names: FILTER_NAMES, error: LOAD_ERROR };
  return compose(listView, pageNavigation, {
    filters: readQuery(link.read(), FILTER_NAMES),
    rows: (initial.rows ?? []).map(toOffer),
    paging: toPaging(initial.paging ?? {}),
    loading: false,
    loadError: "",

    get pageText() {
      return pageText(this.paging);
    },

    get previousUrl() {
      return pageLink(this.filters, this.paging, FILTER_NAMES, -1);
    },

    get nextUrl() {
      return pageLink(this.filters, this.paging, FILTER_NAMES, 1);
    },

    async load() {
      const data = await fetchPage(this, source);
      if (data) {
        this.rows = data.results.map(toOffer);
        this.paging = toPaging(data);
        this.filters.page = String(data.page);
      }
    },
  });
}

// The letter prints itself through the browser; the print rules hide everything else.
export function letterPage(print) {
  return {
    print() {
      print();
    },
  };
}
