import { useState, type SyntheticEvent } from "react";
import { ApiError, fetchHealth, type Health } from "./api.ts";

type State =
  { kind: "idle" } | { kind: "loading" } | { kind: "ok"; health: Health } | { kind: "error"; message: string };

export interface AppProps {
  apiUrl: string;
  fetchFn?: typeof fetch;
}

export function App({ apiUrl, fetchFn }: AppProps) {
  const [state, setState] = useState<State>({ kind: "idle" });

  async function check() {
    setState({ kind: "loading" });
    try {
      const health = await fetchHealth(apiUrl, fetchFn);
      setState({ kind: "ok", health });
    } catch (e) {
      setState({ kind: "error", message: e instanceof ApiError ? e.message : "Something went wrong." });
    }
  }

  // A form, so Enter works too. React 19's types mark FormEvent deprecated: type handlers with SyntheticEvent.
  function onSubmit(event: SyntheticEvent<HTMLFormElement>) {
    event.preventDefault();
    void check();
  }

  return (
    <main>
      <h1>API status</h1>
      <p>
        API: <code>{apiUrl === "" ? "this site" : apiUrl}</code>
      </p>
      <form onSubmit={onSubmit}>
        <button type="submit" disabled={state.kind === "loading"}>
          Check the API
        </button>
      </form>
      <div role="status" aria-live="polite">
        {state.kind === "loading" && <p>Checking…</p>}
        {state.kind === "ok" && (
          <p>
            Status: <strong data-testid="health-status">{state.health.status}</strong>
          </p>
        )}
      </div>
      {state.kind === "error" && (
        <p role="alert" className="error">
          {state.message}
        </p>
      )}
    </main>
  );
}
