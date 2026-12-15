// The Node server's limits through a real server on a loopback port, with timeouts short enough that each test waits
// well under a few seconds.
import { connect, type Socket } from "node:net";

import { Hono } from "hono";
import { afterEach, describe, expect, it } from "vitest";

import { listen } from "../src/node-server.js";

const LIMITS = { readMs: 300, writeMs: 300, idleMs: 300 };

const app = new Hono();
app.get("/", (c) => c.text("ok"));
app.get("/slow", async (c) => {
  await new Promise((resolve) => setTimeout(resolve, 1500)); // well past the write timeout
  return c.text("ok");
});

const open: { close: () => void }[] = [];
afterEach(() => {
  for (const s of open.splice(0)) {
    s.close();
  }
});

async function start(): Promise<number> {
  return new Promise((resolve) => {
    const server = listen({ host: "127.0.0.1", port: 0, limits: LIMITS }, app.fetch, (info) => {
      resolve(info.port);
    });
    open.push({
      close: () => {
        server.close();
        if ("closeAllConnections" in server) {
          server.closeAllConnections();
        }
      },
    });
  });
}

/** Sends raw on a new connection; resolves with everything the server sent and how long until it closed. */
async function exchange(port: number, raw: string, boundMs = 5000): Promise<{ data: string; ms: number }> {
  return new Promise((resolve, reject) => {
    const started = Date.now();
    const socket: Socket = connect(port, "127.0.0.1", () => socket.write(raw));
    let data = "";
    socket.setEncoding("utf8");
    socket.on("data", (chunk: string) => (data += chunk));
    socket.on("error", () => undefined); // a reset counts as closed
    socket.on("close", () => {
      clearTimeout(timer);
      resolve({ data, ms: Date.now() - started });
    });
    const timer = setTimeout(() => {
      socket.destroy();
      reject(new Error(`the server kept the connection open for ${String(boundMs)} ms; got ${JSON.stringify(data)}`));
    }, boundMs);
  });
}

describe("the Node server", () => {
  it("answers a whole request", async () => {
    const port = await start();
    const { data } = await exchange(port, "GET / HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n");
    expect(data).toMatch(/^HTTP\/1\.1 200 /);
  });

  it("cuts off a client that sends its headers too slowly", async () => {
    const port = await start();
    const { data, ms } = await exchange(port, "GET / HTTP/1.1\r\nHost: 127.0.0.1\r\n"); // never the blank line
    expect(data).not.toMatch(/ 200 /);
    expect(ms).toBeGreaterThanOrEqual(250);
  });

  it("cuts off an answer that takes longer than the write timeout", async () => {
    const port = await start();
    const { data, ms } = await exchange(port, "GET /slow HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n");
    expect(data).toBe("");
    expect(ms).toBeLessThan(1500);
  });

  it("closes a kept-alive connection with no next request", async () => {
    const port = await start();
    const { data, ms } = await exchange(port, "GET / HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n");
    expect(data).toMatch(/^HTTP\/1\.1 200 /);
    expect(ms).toBeGreaterThanOrEqual(250);
  });

  it("answers headers over 16 KiB with 431", async () => {
    const port = await start();
    const big = "a".repeat(20 * 1024);
    const { data } = await exchange(port, `GET / HTTP/1.1\r\nHost: 127.0.0.1\r\nX-Big: ${big}\r\n\r\n`);
    expect(data).toMatch(/^HTTP\/1\.1 431 /);
  });
});
