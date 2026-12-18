/// <reference types="vitest/config" />
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv, type Plugin } from "vite";
import { pagePolicy, securityHeaders } from "./scripts/csp.ts";
import { noticesPlugin } from "./scripts/notices.ts";
import { DEV_PORT, HOST, PREVIEW_PORT } from "./scripts/servers.ts";
import { apiBaseUrl, apiProxyTarget, PROXIED_PATHS } from "./src/config.ts";

/** Adds the Content-Security-Policy meta tag to the built page (not in dev, where Vite injects inline scripts). */
function cspMeta(apiUrl: string): Plugin {
  return {
    name: "csp-meta",
    apply: "build",
    transformIndexHtml: () => [
      {
        tag: "meta",
        attrs: { "http-equiv": "Content-Security-Policy", content: pagePolicy(apiUrl) },
        injectTo: "head-prepend",
      },
    ],
  };
}

export default defineConfig(({ mode }) => {
  const env = loadEnv(mode, process.cwd(), "VITE_");
  const apiUrl = apiBaseUrl(env["VITE_API_URL"]);
  // The page calls its own origin by default; the dev server and `vite preview` forward the API's paths to the
  // backend, so the two parts work together with no CORS setting. VITE_API_PROXY is read here only, never built in.
  const target = apiProxyTarget(env["VITE_API_PROXY"]);
  const proxy = Object.fromEntries(PROXIED_PATHS.map((path) => [path, { target, changeOrigin: false }]));
  return {
    // The license notices go into the bundle, served at /third-party-notices.md (scripts/notices.ts).
    plugins: [react(), cspMeta(apiUrl), noticesPlugin(process.cwd())],
    build: { sourcemap: false, assetsInlineLimit: 0 },
    server: { host: HOST, port: DEV_PORT, strictPort: true, proxy },
    preview: { host: HOST, port: PREVIEW_PORT, strictPort: true, headers: securityHeaders(apiUrl), proxy },
    test: {
      environment: "jsdom",
      include: ["src/**/*.test.{ts,tsx}", "scripts/**/*.test.ts"],
      setupFiles: ["./src/test-setup.ts"],
      restoreMocks: true,
    },
  };
});
