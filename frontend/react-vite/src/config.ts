/**
 * The API base URL used when VITE_API_URL is not set at build time: empty, so the page calls its own origin (`/health`,
 * `/api/...`). In development and `vite preview`, Vite proxies those paths to the backend (vite.config.ts); in
 * production, serve the page and the API from one origin.
 */
export const DEFAULT_API_URL = "";

/** Where the dev server and `vite preview` send `/health` and `/api` when VITE_API_PROXY is not set. */
export const DEFAULT_API_PROXY = "http://127.0.0.1:8080";

/** Paths the dev server and `vite preview` forward to the backend. */
export const PROXIED_PATHS = ["/health", "/api"] as const;

function absoluteUrl(name: string, raw: string): URL {
  let url: URL;
  try {
    url = new URL(raw);
  } catch {
    throw new Error(`${name} must be an absolute http(s) URL, got ${JSON.stringify(raw)}`);
  }
  if (url.protocol !== "http:" && url.protocol !== "https:") {
    throw new Error(`${name} must use http or https, got ${JSON.stringify(raw)}`);
  }
  if (url.search !== "" || url.hash !== "" || url.username !== "" || url.password !== "") {
    throw new Error(`${name} must not carry a query, fragment or credentials, got ${JSON.stringify(raw)}`);
  }
  return url;
}

/**
 * Returns the API base URL without a trailing slash: "" (the page's own origin) when unset or blank, else an absolute
 * http(s) URL. Throws on anything else, so a bad VITE_API_URL fails the build (vite.config.ts calls this) instead of
 * shipping a broken page.
 */
export function apiBaseUrl(value: string | undefined): string {
  const raw = value === undefined || value.trim() === "" ? DEFAULT_API_URL : value.trim();
  return raw === "" ? "" : absoluteUrl("VITE_API_URL", raw).href.replace(/\/+$/, "");
}

/** The backend the dev server and `vite preview` proxy to: VITE_API_PROXY, else DEFAULT_API_PROXY. */
export function apiProxyTarget(value: string | undefined): string {
  const raw = value === undefined || value.trim() === "" ? DEFAULT_API_PROXY : value.trim();
  return absoluteUrl("VITE_API_PROXY", raw).origin;
}
