// Registers the page components with Alpine. Loaded as a module before Alpine
// itself, so the components exist when Alpine starts; no inline scripts.
import { createApiClient } from "./api.js";
import { jobsPanel } from "./jobs-panel.js";
import { loginForm, signOut } from "./session.js";

function readJobs() {
  const data = document.getElementById("jobs-data");
  return data ? JSON.parse(data.textContent) : [];
}

function navigate(path) {
  window.location.assign(path);
}

document.addEventListener("alpine:init", () => {
  const api = createApiClient(window.fetch.bind(window), () => document.cookie);
  window.Alpine.data("loginForm", () => loginForm(api, navigate));
  window.Alpine.data("signOut", () => signOut(api, navigate));
  window.Alpine.data("jobsPanel", () => jobsPanel(api, readJobs(), () => window.location.reload()));
});
