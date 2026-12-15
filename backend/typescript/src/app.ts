// The HTTP API: GET /health and GET /api/hello?name=X, both answering JSON. Web-standard APIs only, no Node modules,
// so the same app runs on Node (src/node.ts), Cloudflare Workers or AWS Lambda@Edge with their Hono adapters. A
// request whose Host isn't allowed gets 421 before anything else.
import { Hono } from "hono";

import { type Config, ipv4, ipv6 } from "./config.js";

export class BadName extends Error {
  constructor() {
    super("name must be 1 to the configured number of printable characters");
    this.name = "BadName";
  }
}

// Control, format, surrogate, private-use and unassigned code points.
const UNPRINTABLE = /\p{C}/u;

export function greeting(name: string, maxLength: number): string {
  const who = name === "" ? "world" : name;
  if (Array.from(who).length > maxLength || UNPRINTABLE.test(who) || !who.isWellFormed()) {
    throw new BadName();
  }
  return `Hello, ${who}!`;
}

/**
 * A Host header's name or address without the port, in the form ALLOWED_HOSTS keeps (lower case, IPv6 as URL prints
 * it), or undefined when it isn't one: no Host, a bad port, an IPv6 address with a zone.
 */
export function hostName(header: string | undefined): string | undefined {
  if (header === undefined) {
    return undefined;
  }
  const m = /^\[([^\]]*)\](?::\d*)?$/.exec(header) ?? /^([^:[\]]*)(?::\d*)?$/.exec(header);
  const host = m?.[1];
  if (host === undefined || host === "") {
    return undefined;
  }
  if (header.startsWith("[")) {
    return ipv6(host);
  }
  return ipv4(host) ? host : host.toLowerCase();
}

export function createApp(config: Pick<Config, "maxNameLength" | "allowedHosts">): Hono {
  const app = new Hono();
  const allowed = new Set(config.allowedHosts);
  // First, on every path and method, against DNS rebinding: a hostile page whose own name resolves to this machine
  // is same-origin to the browser, so CORS can't stop it, but its requests carry its name, which isn't on the list.
  app.use(async (c, next) => {
    const host = hostName(c.req.header("host"));
    if (host === undefined || !allowed.has(host)) {
      return c.json({ error: "This server doesn't answer for that host name; see ALLOWED_HOSTS." }, 421);
    }
    await next();
    return undefined;
  });
  app.get("/health", (c) => c.json({ status: "ok" }));
  app.get("/api/hello", (c) => {
    try {
      return c.json({ message: greeting(c.req.query("name") ?? "", config.maxNameLength) });
    } catch (e) {
      if (e instanceof BadName) {
        return c.json({ error: e.message }, 400);
      }
      throw e;
    }
  });
  return app;
}
