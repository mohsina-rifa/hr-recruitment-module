import { fileURLToPath } from "node:url";
import { defineConfig, devices } from "@playwright/test";

const PORT = 8100;
const projectRoot = fileURLToPath(new URL("..", import.meta.url));
const python = process.env.PYTHON_BIN ?? ".venv/bin/python";

// The config starts the application it tests: migrate, seed (no-op when users exist), then serve.
export default defineConfig({
  testDir: ".",
  testMatch: "**/*.spec.mjs",
  fullyParallel: false,
  reporter: [["list"]],
  use: {
    baseURL: `http://127.0.0.1:${PORT}`,
    trace: "retain-on-failure",
  },
  projects: [
    {
      name: "chromium-375",
      use: {
        ...devices["Desktop Chrome"],
        viewport: { width: 375, height: 812 },
      },
    },
  ],
  webServer: {
    command: `${python} manage.py migrate --noinput && ${python} manage.py collectstatic --noinput && ${python} manage.py seed_users && ${python} manage.py seed_leads && ${python} manage.py runserver 127.0.0.1:${PORT} --noreload`,
    cwd: projectRoot,
    url: `http://127.0.0.1:${PORT}/login/`,
    reuseExistingServer: false,
    timeout: 120_000,
  },
});
