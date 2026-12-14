import { describe, expect, it } from "vitest";
import { apiBaseUrl, apiProxyTarget, DEFAULT_API_PROXY } from "./config.ts";

describe("apiBaseUrl", () => {
  it("is the page's own origin when unset or blank", () => {
    expect(apiBaseUrl(undefined)).toBe("");
    expect(apiBaseUrl("  ")).toBe("");
  });

  it("drops trailing slashes and keeps a path", () => {
    expect(apiBaseUrl("https://api.example.invalid/v1/")).toBe("https://api.example.invalid/v1");
  });

  it.each(["not a url", "/api", "ftp://api.example.invalid", "javascript:alert(1)", "https://a.example.invalid/?q=1"])(
    "refuses %s",
    (value) => {
      expect(() => apiBaseUrl(value)).toThrow(/VITE_API_URL/);
    },
  );
});

describe("apiProxyTarget", () => {
  it("defaults to the backend on this machine", () => {
    expect(apiProxyTarget(undefined)).toBe(DEFAULT_API_PROXY);
    expect(apiProxyTarget("")).toBe("http://127.0.0.1:8080");
  });

  it("keeps only the origin and refuses anything but http(s)", () => {
    expect(apiProxyTarget("http://localhost:9000/")).toBe("http://localhost:9000");
    expect(() => apiProxyTarget("file:///etc/passwd")).toThrow(/VITE_API_PROXY/);
  });
});
