// A fetch stand-in for unit tests: the page and the API client take a fetchFn, so a test passes one of these instead
// of patching the global. Reuse it for the project's own API client.
import { vi, type Mock } from "vitest";

/** The URL a fetch call asked for, whether it came as a string, a URL or a Request. */
export function requestUrl(input: RequestInfo | URL): string {
  if (typeof input === "string") return input;
  return input instanceof URL ? input.href : input.url;
}

/** A fetch that answers each call with respond(url, init); the mock records the calls. */
export function stubFetch(
  respond: (url: string, init?: RequestInit) => Response | Promise<Response>,
): Mock<typeof fetch> {
  return vi.fn((input: RequestInfo | URL, init?: RequestInit) => Promise.resolve(respond(requestUrl(input), init)));
}

/** A fetch that answers every call with body as JSON and the given status. */
export function replyJson(body: unknown, status = 200): Mock<typeof fetch> {
  return stubFetch(
    () => new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } }),
  );
}
