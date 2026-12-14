// @vitest-environment node
// One host name and pinned ports for the dev server, `vite preview`, the browser checks and the backend's default
// address, so a busy port or `localhost` resolving to ::1 can't send the page somewhere else.
import { existsSync, readFileSync } from "node:fs";
import { describe, expect, it } from "vitest";
import config from "../vite.config.ts";
import { DEFAULT_API_PROXY } from "../src/config.ts";
import { DEV_PORT, HOST, PREVIEW_PORT } from "./servers.ts";

describe("servers", () => {
  it("pins the dev and preview servers to one host and their ports", () => {
    const resolved = config({ mode: "production", command: "serve" });
    expect(resolved.server).toMatchObject({ host: HOST, port: DEV_PORT, strictPort: true });
    expect(resolved.preview).toMatchObject({ host: HOST, port: PREVIEW_PORT, strictPort: true });
  });

  it("proxies to the backend templates' default address, on the same host", () => {
    expect(new URL(DEFAULT_API_PROXY).hostname).toBe(HOST);
    expect(DEFAULT_API_PROXY).toBe(`http://${HOST}:8080`);
  });

  // testing.md is the template's fragment; in a project its rows are in docs/testing/README.md.
  it.each(["README.md", "testing.md", "../docs/testing/README.md", "playwright.config.ts", ".env.example"])(
    "%s names no other host",
    (file) => {
      const url = new URL(`../${file}`, import.meta.url);
      if (!existsSync(url)) return;
      expect(readFileSync(url, "utf8")).not.toMatch(/localhost|0\.0\.0\.0/);
    },
  );
});
