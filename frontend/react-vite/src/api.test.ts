import fc from "fast-check";
import { describe, expect, it } from "vitest";
import { ApiError, fetchHealth, parseHealth } from "./api.ts";
import { requestUrl, stubFetch } from "./test-fetch.ts";

describe("parseHealth", () => {
  it("accepts an object with a status string", () => {
    expect(parseHealth({ status: "ok", extra: 1 })).toEqual({ status: "ok" });
  });

  it.each([null, [], "ok", 1, {}, { status: 1 }, { status: "" }, { status: "x".repeat(201) }])("refuses %j", (body) => {
    expect(() => parseHealth(body)).toThrow(ApiError);
  });

  // Any JSON value either parses or throws an ApiError; nothing else escapes.
  it("throws only ApiError on any JSON value", () => {
    fc.assert(
      fc.property(fc.jsonValue(), (body) => {
        try {
          const health = parseHealth(body);
          return typeof health.status === "string";
        } catch (e) {
          return e instanceof ApiError;
        }
      }),
    );
  });
});

describe("fetchHealth", () => {
  it("turns a body that is not JSON into an ApiError", async () => {
    const fetchFn = stubFetch(() => new Response("<html>", { status: 200 }));
    await expect(fetchHealth("https://api.example.invalid", fetchFn)).rejects.toThrow("not JSON");
  });

  it("asks for JSON at {baseUrl}/health", async () => {
    const fetchFn = stubFetch(() => new Response(JSON.stringify({ status: "ok" })));
    await expect(fetchHealth("https://api.example.invalid", fetchFn)).resolves.toEqual({ status: "ok" });
    const [input, init] = fetchFn.mock.calls[0] ?? [];
    expect(input === undefined ? "" : requestUrl(input)).toBe("https://api.example.invalid/health");
    expect(new Headers(init?.headers).get("Accept")).toBe("application/json");
  });
});

describe("requestUrl", () => {
  it("reads a string, a URL and a Request alike", () => {
    const url = "https://api.example.invalid/health";
    expect([url, new URL(url), new Request(url)].map(requestUrl)).toEqual([url, url, url]);
  });
});
