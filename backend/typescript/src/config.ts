// The backend's settings. Every limit has a default and a range: it can be changed, never turned off. The values come
// from whatever the runtime offers (process.env on Node, the env binding on Workers), so this file reads no globals.
// An unset setting takes its default; one that is set but empty is refused, so HOST=$TYPO can't quietly mean the
// default.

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
  /** Seconds to read a request's headers and body, from READ_TIMEOUT_SECONDS (default 10, 1–300). */
  readonly readTimeoutSeconds: number;
  /** Seconds a connection may go without a byte either way while a request is handled, from WRITE_TIMEOUT_SECONDS (default 10, 1–300). */
  readonly writeTimeoutSeconds: number;
  /** Seconds a kept-alive connection waits for its next request, from IDLE_TIMEOUT_SECONDS (default 60, 1–3600). */
  readonly idleTimeoutSeconds: number;
  /**
   * Names and addresses a request's Host may name, without a port, from ALLOWED_HOSTS (comma-separated; default the
   * loopback names plus HOST, unless HOST is every interface). Host names in lower case, IPv6 addresses as URL prints
   * them.
   */
  readonly allowedHosts: readonly string[];
}

export type Env = Readonly<Record<string, string | undefined>>;

/** The names a client on this machine sends in Host; ALLOWED_HOSTS defaults to them plus HOST. */
export const LOOPBACK_HOSTS: readonly string[] = ["localhost", "127.0.0.1", "::1"];

/** The most names ALLOWED_HOSTS takes. */
export const MAX_ALLOWED_HOSTS = 16;

function value(env: Env, key: string): string | undefined {
  const raw = env[key];
  if (raw === "") {
    throw new Error(`${key} is set but empty: unset it for the default, or give a value`);
  }
  return raw;
}

function whole(env: Env, key: string, fallback: number, lowest: number, highest: number): number {
  const raw = value(env, key);
  if (raw === undefined) {
    return fallback;
  }
  const n = Number(raw);
  if (!/^\d+$/.test(raw) || n < lowest || n > highest) {
    throw new Error(`${key}=${JSON.stringify(raw)}: want a whole number from ${String(lowest)} to ${String(highest)}`);
  }
  return n;
}

const IPV4 = /^(?:(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)\.){3}(?:25[0-5]|2[0-4]\d|1\d\d|[1-9]?\d)$/;

const HOST_NAME = /^[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)*$/i;

/** An IPv6 address in the form URL prints it (lower case, zeros shortened), or undefined for anything else. */
export function ipv6(raw: string): string | undefined {
  if (!/^[0-9A-Fa-f:.]+$/.test(raw) || !raw.includes(":")) {
    return undefined;
  }
  try {
    return new URL(`http://[${raw}]/`).hostname.slice(1, -1);
  } catch {
    return undefined;
  }
}

/** Whether raw is an IPv4 address, in the dotted form with no leading zeros. */
export function ipv4(raw: string): boolean {
  return IPV4.test(raw);
}

function address(env: Env, key: string, fallback: string): string {
  const raw = value(env, key);
  if (raw === undefined) {
    return fallback;
  }
  if (!ipv4(raw) && ipv6(raw) === undefined) {
    throw new Error(`${key}=${JSON.stringify(raw)}: want an IP address (127.0.0.1, 0.0.0.0, ::)`);
  }
  return raw;
}

/** A host name or IP address in the form the Host check compares: lower case, IPv6 as URL prints it. */
function canonical(host: string): string {
  return ipv6(host) ?? host.toLowerCase();
}

function isEveryAddress(host: string): boolean {
  return host === "0.0.0.0" || host === "::";
}

function allowedHosts(env: Env, host: string): readonly string[] {
  const raw = value(env, "ALLOWED_HOSTS");
  if (raw === undefined) {
    const h = canonical(host);
    return isEveryAddress(h) || LOOPBACK_HOSTS.includes(h) ? LOOPBACK_HOSTS : [...LOOPBACK_HOSTS, h];
  }
  const parts = raw.split(",").map((p) => p.trim());
  if (parts.length > MAX_ALLOWED_HOSTS) {
    throw new Error(`ALLOWED_HOSTS: ${String(parts.length)} hosts; want at most ${String(MAX_ALLOWED_HOSTS)}`);
  }
  const hosts: string[] = [];
  for (const part of parts) {
    if (!ipv4(part) && ipv6(part) === undefined && (part.length > 253 || !HOST_NAME.test(part))) {
      throw new Error(`ALLOWED_HOSTS: ${JSON.stringify(part)}: want a host name or an IP address, without a port`);
    }
    const h = canonical(part);
    if (isEveryAddress(h)) {
      throw new Error(`ALLOWED_HOSTS: ${JSON.stringify(part)} names every address; list the names clients use`);
    }
    if (!hosts.includes(h)) {
      hosts.push(h);
    }
  }
  return hosts;
}

export function loadConfig(env: Env): Config {
  const host = address(env, "HOST", "127.0.0.1");
  return {
    host,
    port: whole(env, "PORT", 8080, 1, 65535),
    maxNameLength: whole(env, "MAX_NAME_LENGTH", 64, 1, 1024),
    readTimeoutSeconds: whole(env, "READ_TIMEOUT_SECONDS", 10, 1, 300),
    writeTimeoutSeconds: whole(env, "WRITE_TIMEOUT_SECONDS", 10, 1, 300),
    idleTimeoutSeconds: whole(env, "IDLE_TIMEOUT_SECONDS", 60, 1, 3600),
    allowedHosts: allowedHosts(env, host),
  };
}
