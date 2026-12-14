import fc from "fast-check";
import { describe, expect, it } from "vitest";

import { BadName, createApp, greeting } from "../src/app.js";

const app = createApp({ maxNameLength: 5 });

async function get(path: string): Promise<{ status: number; type: string | null; body: unknown }> {
  const res = await app.request(path);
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
    expect((await app.request("/health", { method: "POST" })).status).toBe(404);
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
