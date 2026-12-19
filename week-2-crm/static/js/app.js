import { registerCrmComponents } from "./crm-screen.js";

// This module is listed before Alpine's defer script, so it runs first and registers
// the components before Alpine (CSP build) starts.
document.addEventListener("alpine:init", () => {
  registerCrmComponents(window.Alpine, {
    fetchImpl: window.fetch.bind(window),
    doc: document,
    navigate: (path) => window.location.assign(path),
  });
});
