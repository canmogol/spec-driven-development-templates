// A stand-in for the backend, for the browser checks: `vite preview` proxies /health here (VITE_API_PROXY in
// playwright.config.ts), so a check can prove the page reaches its backend through the proxy, with no CORS. It
// answers as the backend templates do; E2E_BACKEND runs the checks against the real backend instead.
import { createServer } from "node:http";

const port = Number(process.argv[2] ?? "18080");

createServer((req, res) => {
  const known = req.method === "GET" && req.url === "/health";
  res.writeHead(known ? 200 : 404, { "Content-Type": "application/json" });
  res.end(JSON.stringify(known ? { status: "ok" } : { error: "There is nothing at this path." }));
}).listen(port, "127.0.0.1");
