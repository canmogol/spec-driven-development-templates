import { describe, expect, it } from "vitest";

import { loadConfig } from "../src/config.js";

describe("loadConfig", () => {
  it("has defaults", () => {
    expect(loadConfig({})).toEqual({ port: 8080, maxNameLength: 64 });
  });

  it("reads the environment", () => {
    expect(loadConfig({ PORT: "9000", MAX_NAME_LENGTH: "5" })).toEqual({ port: 9000, maxNameLength: 5 });
  });

  it("refuses values outside the range, so no limit can be turned off", () => {
    for (const env of [{ PORT: "0" }, { PORT: "x" }, { MAX_NAME_LENGTH: "0" }, { MAX_NAME_LENGTH: "-1" }]) {
      expect(() => loadConfig(env), JSON.stringify(env)).toThrow(/want a whole number/);
    }
  });
});
