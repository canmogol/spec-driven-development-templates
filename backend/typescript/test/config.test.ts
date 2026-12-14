import { describe, expect, it } from "vitest";

import { loadConfig } from "../src/config.js";

describe("loadConfig", () => {
  it("has defaults", () => {
    expect(loadConfig({})).toEqual({ host: "127.0.0.1", port: 8080, maxNameLength: 64 });
  });

  it("reads the environment", () => {
    expect(loadConfig({ HOST: "0.0.0.0", PORT: "9000", MAX_NAME_LENGTH: "5" })).toEqual({
      host: "0.0.0.0",
      port: 9000,
      maxNameLength: 5,
    });
  });

  it("takes only an IP address as HOST", () => {
    for (const host of ["::", "::1", "10.0.0.5", "fd00::1"]) {
      expect(loadConfig({ HOST: host }).host).toBe(host);
    }
    for (const host of [
      "localhost",
      "example.invalid",
      "256.0.0.1",
      "1.2.3",
      "01.2.3.4",
      " 127.0.0.1",
      "fe80::1%eth0",
    ]) {
      expect(() => loadConfig({ HOST: host }), host).toThrow(/want an IP address/);
    }
  });

  it("refuses values outside the range, so no limit can be turned off", () => {
    for (const env of [{ PORT: "0" }, { PORT: "x" }, { MAX_NAME_LENGTH: "0" }, { MAX_NAME_LENGTH: "-1" }]) {
      expect(() => loadConfig(env), JSON.stringify(env)).toThrow(/want a whole number/);
    }
  });
});
