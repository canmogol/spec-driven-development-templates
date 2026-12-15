// The Node entry point: with src/node-server.ts, the only files that touch Node's APIs (process, the HTTP server).
// Other runtimes get their own entry file next to this one and call createApp the same way.
import { createApp } from "./app.js";
import { loadConfig } from "./config.js";
import { listen } from "./node-server.js";

const config = loadConfig(process.env);
const limits = {
  readMs: config.readTimeoutSeconds * 1000,
  writeMs: config.writeTimeoutSeconds * 1000,
  idleMs: config.idleTimeoutSeconds * 1000,
};
const server = listen({ host: config.host, port: config.port, limits }, createApp(config).fetch, (info) => {
  console.log(
    JSON.stringify({
      level: "info",
      msg: "listening",
      host: info.address,
      port: info.port,
      allowedHosts: config.allowedHosts,
    }),
  );
});

for (const signal of ["SIGINT", "SIGTERM"] as const) {
  process.once(signal, () => {
    server.close(() => process.exit(0));
  });
}
