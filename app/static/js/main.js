// Registers the page components with Alpine. Loaded as a module before Alpine
// itself, so the components exist when Alpine starts; no inline scripts.
import { createApiClient } from "./api.js";
import { applyForm } from "./apply-form.js";
import { jobsPanel } from "./jobs-panel.js";
import { loginForm, signOut } from "./session.js";

// Data the server rendered into a JSON script element (Django's json_script).
function readJson(id, fallback) {
  const data = document.getElementById(id);
  return data ? JSON.parse(data.textContent) : fallback;
}

function navigate(path) {
  window.location.assign(path);
}

document.addEventListener("alpine:init", () => {
  const api = createApiClient(window.fetch.bind(window), () => document.cookie);
  window.Alpine.data("loginForm", () => loginForm(api, navigate));
  window.Alpine.data("signOut", () => signOut(api, navigate));
  window.Alpine.data("jobsPanel", () =>
    jobsPanel(api, readJson("jobs-data", []), () => window.location.reload()),
  );
  window.Alpine.data("applyForm", () =>
    applyForm(api, readJson("apply-state", {}), (form) => new FormData(form)),
  );
});
