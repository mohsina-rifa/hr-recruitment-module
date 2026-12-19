import { defineConfig } from "vitest/config";

export default defineConfig({
  test: {
    include: ["tests/screen/**/*.test.mjs"],
    environment: "node",
    coverage: {
      provider: "v8",
      include: ["static/js/**/*.js"],
      reporter: ["text", "html", "json-summary"],
      reportsDirectory: "reports/web",
      // Floor from the team Testing Posture: web at least 65% line coverage. Not lowered.
      thresholds: { lines: 65 },
    },
  },
});
