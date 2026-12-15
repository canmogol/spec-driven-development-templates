// The Node HTTP server with every limit applied: reading a request, a connection with nothing moving while a request
// is handled, an idle kept-alive connection and the size of the headers are each bounded. Node-only, like src/node.ts.
import { type ServerType, serve } from "@hono/node-server";

/** The server's limits, in milliseconds (the settings are seconds; tests use less). */
export interface Limits {
  /** Reading a request's headers and body (Node's headersTimeout and requestTimeout). */
  readonly readMs: number;
  /** A connection with no byte sent or received while a request is handled is destroyed (Node's server timeout). */
  readonly writeMs: number;
  /** A kept-alive connection's wait for its next request (Node's keepAliveTimeout). */
  readonly idleMs: number;
}

/** Headers over this many bytes get 431. */
export const MAX_HEADER_BYTES = 16 * 1024;

export function listen(
  options: { readonly host: string; readonly port: number; readonly limits: Limits },
  fetch: (request: Request) => Response | Promise<Response>,
  onListening?: (address: { address: string; port: number }) => void,
): ServerType {
  const { readMs, writeMs, idleMs } = options.limits;
  const server = serve(
    {
      fetch,
      hostname: options.host,
      port: options.port,
      serverOptions: {
        headersTimeout: readMs,
        requestTimeout: readMs,
        keepAliveTimeout: idleMs,
        // Node checks the read timeouts on this interval (30 s by default), so it bounds how late they fire.
        connectionsCheckingInterval: Math.min(1000, readMs),
        maxHeaderSize: MAX_HEADER_BYTES,
      },
    },
    onListening,
  );
  // With no "timeout" listener, Node destroys a socket that stays silent this long.
  server.setTimeout(writeMs);
  return server;
}
