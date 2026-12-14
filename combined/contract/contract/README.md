# The API contract

One contract for the backend and the parts that call it (`frontend/`, `cli/`). The examples are the executable part:
`scripts/backend.py replay` sends every request to the real backend and matches every answer, in CI's `contract`
job on every pull request. Change the API by changing these files first; the replay then shows what has to follow.

| File | What it is |
| --- | --- |
| `examples/*.json` | Request and answer pairs, replayed in order against a new backend per file |
| `openapi.yaml` (add it with the first real endpoint) | The API's paths, bodies, statuses and error shape, for people and client generators |

## An example file

```json
{
  "description": "What the steps show",
  "settings": {"MAX_NAME_LENGTH": "3"},
  "steps": [
    {
      "request": {"method": "GET", "path": "/api/hello?name=Ada", "headers": {"Accept": "application/json"}},
      "response": {"status": 200, "headers": {"Content-Type": "application/json"}, "body": {"message": "Hello, Ada!"}}
    }
  ]
}
```

| Key | Meaning |
| --- | --- |
| `description` | What the steps show (required) |
| `settings` | Optional environment variables for this file's backend, as the backend reads them; the rest are defaults |
| `steps` | Run in order against a new backend, started for this file |
| `request.method`, `request.path` | The request line; the path starts with `/` and may carry a query |
| `request.headers` | Sent as given |
| `request.body` | A JSON body (sent with `Content-Type: application/json` unless `headers` names one); `rawBody` instead sends the exact text |
| `response.status` | Must match |
| `response.headers` | Each named header must have this value; `null` means it must be absent; `"$any"` means present. Others aren't checked |
| `response.body` | Must equal the JSON answer, where the string `"$any"` matches any value; no `body` means an empty answer |

Anything else in a file is an error, so a typo can't make a step pass. `scripts/tests/test_backend.py` proves each
kind of difference fails.

## Who reads it

| Part | Does |
| --- | --- |
| Backend | `scripts/backend.py replay`: every example against the running backend (`backend/serve.sh`), in the `contract` job |
| Frontend, CLI | Their API clients' tests read the same answers: parse each `response.body`, successes into typed values and errors into the error shape |

`"$any"` keeps an example true for every backend stack (error messages differ); a project that needs ids or
timestamps matched by shape adds that rule to `scripts/backend.py` with a test.
