// The parts the staff list panels share (applicants, interviews, My interviews): the query
// in the link, the list's screen states, paging, and loading one page from the API. Each
// panel is built with compose(), which keeps the getters as getters; an object spread
// would copy their values once and lose them.
import { fieldMessages } from "./api.js";

export function compose(...parts) {
  const panel = {};
  for (const part of parts) {
    Object.defineProperties(panel, Object.getOwnPropertyDescriptors(part));
  }
  return panel;
}

// Only the fields that are set, in the order `names` gives them.
export function buildQuery(filters, names) {
  const params = new URLSearchParams();
  for (const name of names) {
    const value = String(filters[name] ?? "");
    if (value !== "") {
      params.set(name, value);
    }
  }
  const query = params.toString();
  return query ? `?${query}` : "";
}

export function readQuery(search, names) {
  const params = new URLSearchParams(search);
  return Object.fromEntries(names.map((name) => [name, params.get(name) ?? ""]));
}

export function toPaging(data) {
  return { count: data.count ?? 0, page: data.page ?? 1, page_size: data.page_size ?? 20 };
}

// The link to the page `offset` away from the current one, or "" when there is none.
export function pageLink(filters, paging, names, offset) {
  const page = paging.page + offset;
  const last = Math.max(1, Math.ceil(paging.count / paging.page_size));
  return page >= 1 && page <= last ? buildQuery({ ...filters, page }, names) : "";
}

// Needs `rows`, `loading` and `loadError` on the panel.
export const listView = {
  // The server's own rows and links are for browsers without the script.
  get plain() {
    return false;
  },

  get hasRows() {
    return this.rows.length > 0;
  },

  get isEmpty() {
    return !this.loading && this.loadError === "" && this.rows.length === 0;
  },

  findRow(id) {
    return this.rows.find((row) => String(row.id) === String(id));
  },
};

// Needs `filters`, `paging` and `load()` on the panel.
export const pageNavigation = {
  async applyFilters() {
    this.filters.page = "";
    await this.load();
  },

  async previousPage() {
    this.filters.page = String(this.paging.page - 1);
    await this.load();
  },

  async nextPage() {
    this.filters.page = String(this.paging.page + 1);
    await this.load();
  },
};

// Writes the filters to the link and fetches the page. Answers the page's data, or null
// after showing the error in the panel: a 422 names the bad filter, anything else gets
// `source.error`, so a failed load never leaves a blank panel.
export async function fetchPage(panel, source) {
  const query = buildQuery(panel.filters, source.names);
  source.link.write(query);
  panel.loading = true;
  panel.loadError = "";
  const result = await source.api.get(`${source.path}${query}`);
  panel.loading = false;
  if (!result.ok) {
    panel.rows = [];
    const fields = Object.values(fieldMessages(result.fields));
    panel.loadError = result.status === 422 && fields.length ? fields.join(" ") : source.error;
    return null;
  }
  return result.data;
}
