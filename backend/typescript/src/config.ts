// The backend's settings. Every limit has a default and a range: it can be changed, never turned off. The values come
// from whatever the runtime offers (process.env on Node, the env binding on Workers), so this file reads no globals.

export interface Config {
  /**
   * Address the Node server listens on, from HOST: an IP address, default 127.0.0.1 so only this machine reaches the
   * sample (it has no authentication); a container sets 0.0.0.0.
   */
  readonly host: string;
  /** Port the Node server listens on, from PORT (default 8080). */
  readonly port: number;
  /** Longest name /api/hello accepts, in characters, from MAX_NAME_LENGTH (default 64). */
  readonly maxNameLength: number;
}

export type Env = Readonly<Record<string, string | undefined>>;

function whole(env: Env, key: string, fallback: number, lowest: number, highest: number): number {
  const raw = env[key];
  if (raw === undefined || raw === "") {
    return fallback;
  }
  const value = Number(raw);
  if (!/^\d+$/.test(raw) || value < lowest || value > highest) {
    throw new Error(`${key}=${JSON.stringify(raw)}: want a whole number from ${String(lowest)} to ${String(highest)}`);
  }
  return value;
}

const IPV4 = /^(?:(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\.){3}(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)$/;

function isIPv6(raw: string): boolean {
  if (!/^[0-9A-Fa-f:.]+$/.test(raw) || !raw.includes(":")) {
    return false;
  }
  try {
    return new URL(`http://[${raw}]/`).hostname !== "";
  } catch {
    return false;
  }
}

function address(env: Env, key: string, fallback: string): string {
  const raw = env[key];
  if (raw === undefined || raw === "") {
    return fallback;
  }
  if (!IPV4.test(raw) && !isIPv6(raw)) {
    throw new Error(`${key}=${JSON.stringify(raw)}: want an IP address (127.0.0.1, 0.0.0.0, ::)`);
  }
  return raw;
}

export function loadConfig(env: Env): Config {
  return {
    host: address(env, "HOST", "127.0.0.1"),
    port: whole(env, "PORT", 8080, 1, 65535),
    maxNameLength: whole(env, "MAX_NAME_LENGTH", 64, 1, 1024),
  };
}
