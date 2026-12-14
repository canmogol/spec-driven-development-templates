/**
 * Where the dev server, `vite preview` and the browser checks run: one host name (an IP address, so `localhost`
 * resolving to ::1 first can't send a request elsewhere) and pinned ports. With strictPort, a busy port stops Vite
 * instead of moving it to another port quietly. vite.config.ts and playwright.config.ts read these.
 */
export const HOST = "127.0.0.1";
export const DEV_PORT = 5173;
export const PREVIEW_PORT = 4173;
/** The stand-in backend the browser checks start (e2e/stand-in-api.ts), unless E2E_BACKEND names the real one. */
export const STAND_IN_PORT = 18080;
