import { defineConfig, devices } from "@playwright/test";
import { HOST, PREVIEW_PORT, STAND_IN_PORT } from "./scripts/servers.ts";

// Browser checks run in CI against `vite preview` of the production build. Chromium only: see README.md
// ("Browsers") for why WebKit and Firefox are left out and how to add them.
//
// `vite preview` proxies /health and /api to a backend: the stand-in (e2e/stand-in-api.ts) by default, so the
// frontend's own job needs no other toolchain; with E2E_BACKEND set to a command that starts the real backend in the
// foreground (the e2e-frontend workflow sets `../backend/serve.sh`), that backend instead, on the same port.
const ci = process.env["CI"] !== undefined && process.env["CI"] !== "";
const realBackend = process.env["E2E_BACKEND"] ?? "";
const api = `http://${HOST}:${String(STAND_IN_PORT)}`;

export default defineConfig({
  testDir: "e2e",
  fullyParallel: true,
  forbidOnly: ci,
  retries: 0,
  ...(ci ? { workers: 2 } : {}),
  reporter: ci ? [["list"], ["html", { open: "never" }]] : "list",
  use: {
    baseURL: `http://${HOST}:${String(PREVIEW_PORT)}`,
    screenshot: "only-on-failure",
    trace: "retain-on-failure",
  },
  projects: [{ name: "chromium", use: { ...devices["Desktop Chrome"] } }],
  webServer: [
    {
      command: realBackend === "" ? `node e2e/stand-in-api.ts ${String(STAND_IN_PORT)}` : realBackend,
      env: { HOST, PORT: String(STAND_IN_PORT) },
      url: `${api}/health`,
      reuseExistingServer: !ci,
      // A real backend may build first (Maven, cargo); the stand-in starts at once.
      timeout: realBackend === "" ? 30_000 : 300_000,
    },
    {
      command: "npm run preview",
      url: `http://${HOST}:${String(PREVIEW_PORT)}`,
      env: { VITE_API_PROXY: api },
      reuseExistingServer: !ci,
      timeout: 60_000,
    },
  ],
});
