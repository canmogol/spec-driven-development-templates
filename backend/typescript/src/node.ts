// The Node entry point: the one file that touches Node's APIs (process, the HTTP server). Other runtimes get their
// own entry file next to this one and call createApp the same way.
import { serve } from "@hono/node-server";

import { createApp } from "./app.js";
import { loadConfig } from "./config.js";

const config = loadConfig(process.env);
const server = serve({ fetch: createApp(config).fetch, hostname: config.host, port: config.port }, (info) => {
  console.log(JSON.stringify({ level: "info", msg: "listening", host: info.address, port: info.port }));
});

for (const signal of ["SIGINT", "SIGTERM"] as const) {
  process.once(signal, () => {
    server.close(() => process.exit(0));
  });
}
