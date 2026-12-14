// The HTTP API: GET /health and GET /api/hello?name=X, both answering JSON. Web-standard APIs only, no Node modules,
// so the same app runs on Node (src/node.ts), Cloudflare Workers or AWS Lambda@Edge with their Hono adapters.
import { Hono } from "hono";

import type { Config } from "./config.js";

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

export function createApp(config: Pick<Config, "maxNameLength">): Hono {
  const app = new Hono();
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
