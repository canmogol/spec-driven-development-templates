// A stand-in for the backend, for the browser checks: `vite preview` proxies /health here (VITE_API_PROXY in
// playwright.config.ts), so a check can prove the page reaches its backend through the proxy, with no CORS.
import { createServer } from "node:http";

const port = Number(process.argv[2] ?? "18080");

createServer((req, res) => {
  const known = req.method === "GET" && req.url === "/health";
  res.writeHead(known ? 200 : 404, { "Content-Type": "application/json" });
  res.end(JSON.stringify(known ? { status: "proxied" } : { error: "not found" }));
}).listen(port, "127.0.0.1");
