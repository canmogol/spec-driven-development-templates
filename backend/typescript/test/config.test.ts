import { describe, expect, it } from "vitest";

import { loadConfig } from "../src/config.js";

const LOOPBACK = ["localhost", "127.0.0.1", "::1"];

describe("loadConfig", () => {
  it("has defaults", () => {
    expect(loadConfig({})).toEqual({
      host: "127.0.0.1",
      port: 8080,
      maxNameLength: 64,
      readTimeoutSeconds: 10,
      writeTimeoutSeconds: 10,
      idleTimeoutSeconds: 60,
      allowedHosts: LOOPBACK,
    });
  });

  it("reads the environment", () => {
    expect(
      loadConfig({
        HOST: "0.0.0.0",
        PORT: "9000",
        MAX_NAME_LENGTH: "5",
        READ_TIMEOUT_SECONDS: "2",
        WRITE_TIMEOUT_SECONDS: "3",
        IDLE_TIMEOUT_SECONDS: "4",
        ALLOWED_HOSTS: " App.Example.invalid ,10.0.0.5",
      }),
    ).toEqual({
      host: "0.0.0.0",
      port: 9000,
      maxNameLength: 5,
      readTimeoutSeconds: 2,
      writeTimeoutSeconds: 3,
      idleTimeoutSeconds: 4,
      allowedHosts: ["app.example.invalid", "10.0.0.5"],
    });
  });

  it("refuses a setting that is set but empty", () => {
    for (const key of [
      "HOST",
      "PORT",
      "MAX_NAME_LENGTH",
      "READ_TIMEOUT_SECONDS",
      "WRITE_TIMEOUT_SECONDS",
      "IDLE_TIMEOUT_SECONDS",
      "ALLOWED_HOSTS",
    ]) {
      expect(() => loadConfig({ [key]: "" }), key).toThrow(`${key} is set but empty`);
    }
  });

  it("takes the timeouts up to their range ends", () => {
    for (const [key, highest] of [
      ["READ_TIMEOUT_SECONDS", "300"],
      ["WRITE_TIMEOUT_SECONDS", "300"],
      ["IDLE_TIMEOUT_SECONDS", "3600"],
    ] as const) {
      expect(() => loadConfig({ [key]: "1" })).not.toThrow();
      expect(() => loadConfig({ [key]: highest })).not.toThrow();
      expect(() => loadConfig({ [key]: "0" }), key).toThrow(/want a whole number/);
      expect(() => loadConfig({ [key]: String(Number(highest) + 1) }), key).toThrow(/want a whole number/);
    }
  });

  it("allows the loopback names plus HOST, unless HOST is every interface", () => {
    expect(loadConfig({ HOST: "10.0.0.5" }).allowedHosts).toEqual([...LOOPBACK, "10.0.0.5"]);
    expect(loadConfig({ HOST: "fd00::5" }).allowedHosts).toEqual([...LOOPBACK, "fd00::5"]);
    for (const host of ["0.0.0.0", "::", "0:0::0", "0:0::1", "127.0.0.1"]) {
      expect(loadConfig({ HOST: host }).allowedHosts, host).toEqual(LOOPBACK);
    }
    expect(loadConfig({ HOST: "10.0.0.5", ALLOWED_HOSTS: "app.example.invalid" }).allowedHosts).toEqual([
      "app.example.invalid",
    ]);
  });

  it("refuses ALLOWED_HOSTS values that name no host", () => {
    for (const bad of [
      "*",
      "0.0.0.0",
      "::",
      "localhost:8080",
      "[::1]",
      "fe80::1%eth0",
      "a,,b",
      "app.example.invalid.",
      "-x.example.invalid",
      "http://localhost",
      "a,".repeat(16) + "a",
      "a.".repeat(127) + "a",
    ]) {
      expect(() => loadConfig({ ALLOWED_HOSTS: bad }), bad).toThrow(/ALLOWED_HOSTS/);
    }
    expect(loadConfig({ ALLOWED_HOSTS: "a,".repeat(15) + "a" }).allowedHosts).toEqual(["a"]);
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
