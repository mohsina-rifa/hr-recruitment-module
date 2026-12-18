// One client for every API call: same-origin cookies, the CSRF header, and one
// result shape { ok, status, data, fields, message } whatever the answer was.

const UNREACHABLE = "The server could not be reached. Check your connection and try again.";
const UNEXPECTED = "Something went wrong. Please try again.";

export function readCsrfToken(cookieString) {
  const prefix = "csrftoken=";
  const cookie = cookieString
    .split(";")
    .map((part) => part.trim())
    .find((part) => part.startsWith(prefix));
  return cookie ? decodeURIComponent(cookie.slice(prefix.length)) : "";
}

export function toResult(status, data) {
  const ok = status >= 200 && status < 300;
  if (ok) {
    return { ok, status, data, fields: {}, message: "" };
  }
  const body = data ?? {};
  return {
    ok,
    status,
    data: body,
    fields: body.fields ?? {},
    message: body.message ?? UNEXPECTED,
  };
}

// The API sends a list of messages per field; a form shows them as one line.
export function fieldMessages(fields) {
  return Object.fromEntries(
    Object.entries(fields).map(([name, messages]) => [
      name,
      Array.isArray(messages) ? messages.join(" ") : String(messages),
    ]),
  );
}

export function createApiClient(fetchFn, readCookies) {
  async function send(method, url, body) {
    const headers = { Accept: "application/json", "X-CSRFToken": readCsrfToken(readCookies()) };
    const init = { method, headers, credentials: "same-origin" };
    if (body instanceof FormData) {
      // The browser sets the multipart Content-Type itself, with its boundary.
      init.body = body;
    } else if (body !== undefined) {
      headers["Content-Type"] = "application/json";
      init.body = JSON.stringify(body);
    }
    let response;
    try {
      response = await fetchFn(url, init);
    } catch {
      return toResult(0, { message: UNREACHABLE });
    }
    const data = response.status === 204 ? null : await response.json().catch(() => null);
    return toResult(response.status, data);
  }

  return {
    get: (url) => send("GET", url),
    post: (url, body) => send("POST", url, body),
    patch: (url, body) => send("PATCH", url, body),
  };
}
