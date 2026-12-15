import fc from "fast-check";
import { describe, expect, it } from "vitest";

import { BadName, createApp, greeting, hostName } from "../src/app.js";

const app = createApp({ maxNameLength: 5, allowedHosts: ["localhost", "127.0.0.1", "::1", "app.example.invalid"] });

// app.request sends no Host header of its own; a server always gets one.
function request(path: string, init: { method?: string } = {}, host = "127.0.0.1:8080"): Promise<Response> {
  return Promise.resolve(app.request(path, { ...init, headers: { host } }));
}

async function get(path: string, host?: string): Promise<{ status: number; type: string | null; body: unknown }> {
  const res = await request(path, {}, host);
  return { status: res.status, type: res.headers.get("content-type"), body: await res.json() };
}

describe("GET /health", () => {
  it("answers ok", async () => {
    expect(await get("/health")).toEqual({ status: 200, type: "application/json", body: { status: "ok" } });
  });
});

describe("GET /api/hello", () => {
  it("greets the world or the name given", async () => {
    expect((await get("/api/hello")).body).toEqual({ message: "Hello, world!" });
    expect((await get("/api/hello?name=Ada")).body).toEqual({ message: "Hello, Ada!" });
  });

  it("refuses names that are too long or not printable", async () => {
    for (const name of ["toolong", "a%00b", "%E2%80%AE"]) {
      const res = await get(`/api/hello?name=${name}`);
      expect(res.status, name).toBe(400);
      expect(res.body).toHaveProperty("error");
    }
  });

  it("answers other methods with 404", async () => {
    expect((await request("/health", { method: "POST" })).status).toBe(404);
  });
});

describe("the Host check", () => {
  it("answers the allowed names, with or without a port, in any case", async () => {
    for (const host of [
      "localhost",
      "localhost:8080",
      "LOCALHOST:1",
      "127.0.0.1",
      "[::1]:8080",
      "[::1]",
      "[0:0::1]",
      "app.example.invalid",
      "APP.example.invalid:80",
    ]) {
      expect((await get("/health", host)).status, host).toBe(200);
    }
  });

  it("refuses any other Host with 421 in the error shape, on every path and method", async () => {
    for (const host of [
      "rebind.example.invalid",
      "rebind.example.invalid:8080",
      "localhost.",
      "",
      "127.0.0.2",
      "[::ffff:127.0.0.1]",
      "0.0.0.0",
      "[fe80::1%25lo]",
      "::1",
      "localhost:x",
      "app.example.invalid.",
      "127.0.0.1.nip.io",
      "localhost.rebind.example.invalid",
    ]) {
      for (const [method, path] of [
        ["GET", "/health"],
        ["GET", "/api/hello?name=Ada"],
        ["POST", "/api/hello"],
        ["OPTIONS", "/health"],
        ["GET", "/nothing"],
      ] as const) {
        const res = await request(path, { method }, host);
        expect(res.status, `${host} ${method} ${path}`).toBe(421);
        expect(res.headers.get("content-type")).toBe("application/json");
        expect(Object.keys((await res.json()) as object)).toEqual(["error"]);
      }
    }
  });

  it("refuses every request when no host is allowed", async () => {
    const none = createApp({ maxNameLength: 5, allowedHosts: [] });
    expect((await none.request("/health", { headers: { host: "127.0.0.1" } })).status).toBe(421);
  });

  it("reads the name from a Host header", () => {
    expect(hostName(undefined)).toBeUndefined();
    expect(hostName("[::1]:x")).toBeUndefined();
    expect(hostName("a:b:c")).toBeUndefined();
    expect(hostName("Example.Invalid:443")).toBe("example.invalid");
    expect(hostName("[0:0:0:0:0:0:0:1]")).toBe("::1");
  });
});

describe("greeting", () => {
  it("accepts exactly the limit", () => {
    expect(greeting("ééééé", 5)).toBe("Hello, ééééé!");
    expect(() => greeting("éééééé", 5)).toThrow(BadName);
  });

  // Property test: fast-check prints the seed and the shrunk input when it fails; rerun with { seed, path }.
  it("either greets or throws BadName, for any string", () => {
    fc.assert(
      fc.property(fc.string({ unit: "binary", maxLength: 80 }), (name) => {
        try {
          const got = greeting(name, 64);
          expect(got.startsWith("Hello, ") && got.endsWith("!")).toBe(true);
        } catch (e) {
          expect(e).toBeInstanceOf(BadName);
        }
      }),
    );
  });
});
