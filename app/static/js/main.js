// Registers the page components with Alpine. Loaded as a module before Alpine
// itself, so the components exist when Alpine starts; no inline scripts.
import { createApiClient } from "./api.js";
import { applicantsPanel } from "./applicants-panel.js";
import { applyForm } from "./apply-form.js";
import { interviewsPanel } from "./interviews-panel.js";
import { jobsPanel } from "./jobs-panel.js";
import { myInterviews } from "./my-interviews.js";
import { letterPage, offersPage } from "./offers-page.js";
import { loginForm, signOut } from "./session.js";

// Data the server rendered into a JSON script element (Django's json_script).
function readJson(id, fallback) {
  const data = document.getElementById(id);
  return data ? JSON.parse(data.textContent) : fallback;
}

function navigate(path) {
  window.location.assign(path);
}

// The address bar as the staff panels read and update it: filters stay in the link.
const pageLink = {
  read: () => window.location.search,
  write: (query) => window.history.replaceState(null, "", `${window.location.pathname}${query}`),
};

document.addEventListener("alpine:init", () => {
  const api = createApiClient(window.fetch.bind(window), () => document.cookie);
  window.Alpine.data("loginForm", () => loginForm(api, navigate));
  window.Alpine.data("signOut", () => signOut(api, navigate));
  window.Alpine.data("jobsPanel", () =>
    jobsPanel(api, readJson("jobs-data", []), () => window.location.reload()),
  );
  window.Alpine.data("applicantsPanel", () =>
    applicantsPanel(api, readJson("applicants-data", {}), pageLink),
  );
  window.Alpine.data("interviewsPanel", () =>
    interviewsPanel(api, readJson("interviews-data", {}), pageLink),
  );
  window.Alpine.data("myInterviews", () =>
    myInterviews(api, readJson("my-interviews-data", {}), pageLink),
  );
  window.Alpine.data("offersPage", () =>
    offersPage(api, readJson("offers-data", {}), pageLink),
  );
  window.Alpine.data("letterPage", () => letterPage(() => window.print()));
  window.Alpine.data("applyForm", () =>
    applyForm(api, readJson("apply-state", {}), (form) => new FormData(form)),
  );
});
