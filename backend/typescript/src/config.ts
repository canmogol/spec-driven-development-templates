// The backend's settings. Every limit has a default and a range: it can be changed, never turned off. The values come
// from whatever the runtime offers (process.env on Node, the env binding on Workers), so this file reads no globals.

export interface Config {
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

export function loadConfig(env: Env): Config {
  return {
    port: whole(env, "PORT", 8080, 1, 65535),
    maxNameLength: whole(env, "MAX_NAME_LENGTH", 64, 1, 1024),
  };
}
