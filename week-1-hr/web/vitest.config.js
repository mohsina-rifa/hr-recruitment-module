import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";

// The browser code lives in the Django app (app/static/js); running from the
// repository root lets coverage measure those files directly.
const repoRoot = fileURLToPath(new URL("..", import.meta.url));

export default defineConfig({
  // Keep Vite's cache inside web/ rather than a node_modules folder at the root.
  cacheDir: fileURLToPath(new URL("node_modules/.vite", import.meta.url)),
  test: {
    root: repoRoot,
    include: ["web/tests/**/*.test.js"],
    environment: "node",
    coverage: {
      provider: "v8",
      include: ["app/static/js/**/*.js"],
      reporter: ["text", "html"],
      reportsDirectory: "coverage/web",
      thresholds: { lines: 65 },
    },
  },
});
