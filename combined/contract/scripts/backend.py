#!/usr/bin/env python3
"""Starts the real backend for the checks that need it, and replays the API contract against it.

Usage:
  python3 -I scripts/backend.py replay [--serve CMD] [--timeout S] [--examples DIR]
  python3 -I scripts/backend.py run [--serve CMD] [--timeout S] -- COMMAND [ARG]...

replay: every `contract/examples/*.json` (contract/README.md has the format), each against a new backend started with
the example's settings; one line per step; exit 1 if a step differs.

run: starts one backend, runs COMMAND with `API_URL` set to it (`http://127.0.0.1:PORT`), then stops the backend;
exits with COMMAND's code.

The backend is `backend/serve.sh` (--serve names another program with the same interface): `serve.sh build` once,
then `serve.sh run` for each start, with HOST=127.0.0.1, a free PORT and the settings in its environment. It is
ready when `GET /health` answers 200, within --timeout seconds (default 120); it is stopped with SIGTERM, then
SIGKILL after 10 seconds. Requests go to 127.0.0.1 only, with no proxy. Exit 2 on bad usage or a malformed example.
"""
import argparse
import glob
import http.client
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOST = "127.0.0.1"
ANY = "$any"
EXAMPLE_KEYS = {"description", "settings", "steps"}
REQUEST_KEYS = {"method", "path", "headers", "body", "rawBody"}
RESPONSE_KEYS = {"status", "headers", "body"}
STOP_GRACE = 10
STARTS = 3


class Bad(Exception):
    """A malformed example or bad usage: exit 2."""


class Failed(Exception):
    """The backend didn't build or start: exit 1."""


def free_port():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.bind((HOST, 0))
        return s.getsockname()[1]


def request(port, method, path, headers=None, body=None, timeout=10):
    """One HTTP request to the backend; returns (status, headers as a lower-case dict of lists, body bytes)."""
    conn = http.client.HTTPConnection(HOST, port, timeout=timeout)
    try:
        conn.request(method, path, body=body, headers=headers or {})
        res = conn.getresponse()
        seen = {}
        for k, v in res.getheaders():
            seen.setdefault(k.lower(), []).append(v)
        return res.status, seen, res.read()
    finally:
        conn.close()


class Backend:
    """A running backend: started by start(), stopped by stop()."""

    def __init__(self, serve, timeout, settings=None):
        self.serve, self.timeout, self.settings = serve, timeout, dict(settings or {})
        self.proc, self.port = None, None
        self.log = tempfile.TemporaryFile()  # noqa: SIM115 - the server writes to it until stop(); closed in __exit__

    def start(self):
        for _ in range(STARTS):
            self.port = free_port()
            env = {**os.environ, **self.settings, "HOST": HOST, "PORT": str(self.port)}
            # A process group of its own, so a wrapper script and the server it runs stop together.
            self.proc = subprocess.Popen([self.serve, "run"], env=env, stdout=self.log, stderr=subprocess.STDOUT,
                                         stdin=subprocess.DEVNULL, start_new_session=True)
            deadline = time.monotonic() + self.timeout
            while time.monotonic() < deadline:
                if self.proc.poll() is not None:
                    break  # it exited: the port was taken, or it can't start; try again, then give up
                try:
                    if request(self.port, "GET", "/health", timeout=2)[0] == 200:
                        return self
                except OSError:
                    pass
                time.sleep(0.1)  # starting: poll every 100 ms until the deadline
            else:
                self.stop()
                raise Failed(f"the backend didn't answer GET /health within {self.timeout} s\n{self.output()}")
        raise Failed(f"the backend exited before it answered (exit {self.proc.returncode})\n{self.output()}")

    def stop(self):
        if self.proc is None or self.proc.poll() is not None:
            return
        try:
            os.killpg(self.proc.pid, signal.SIGTERM)
            self.proc.wait(STOP_GRACE)
        except subprocess.TimeoutExpired:
            os.killpg(self.proc.pid, signal.SIGKILL)
            self.proc.wait()
        except ProcessLookupError:
            pass

    def output(self):
        self.log.seek(0)
        return self.log.read().decode("utf-8", "replace")

    def __enter__(self):
        return self.start()

    def __exit__(self, *_):
        self.stop()
        self.log.close()


def build(serve):
    p = subprocess.run([serve, "build"], stdin=subprocess.DEVNULL, check=False)
    if p.returncode != 0:
        raise Failed(f"{serve} build failed (exit {p.returncode})")


def load_example(path):
    name = os.path.basename(path)
    try:
        with open(path, encoding="utf-8") as f:
            ex = json.load(f)
    except (OSError, ValueError) as e:
        raise Bad(f"{name}: {e}") from e
    if not isinstance(ex, dict) or set(ex) - EXAMPLE_KEYS or not isinstance(ex.get("description"), str) \
            or not ex.get("steps") or not isinstance(ex["steps"], list):
        raise Bad(f"{name}: want an object with a description, steps and optional settings, and no other keys")
    settings = ex.get("settings", {})
    if not isinstance(settings, dict) or not all(isinstance(v, str) for v in settings.values()):
        raise Bad(f"{name}: settings must map names to strings")
    for i, step in enumerate(ex["steps"], 1):
        req, res = (step.get("request"), step.get("response")) if isinstance(step, dict) else (None, None)
        if not isinstance(req, dict) or not isinstance(res, dict) or set(step) != {"request", "response"} \
                or set(req) - REQUEST_KEYS or set(res) - RESPONSE_KEYS:
            raise Bad(f"{name} step {i}: want request ({', '.join(sorted(REQUEST_KEYS))}) and response"
                      f" ({', '.join(sorted(RESPONSE_KEYS))})")
        if not isinstance(req.get("method"), str) or not str(req.get("path", "")).startswith("/") \
                or not isinstance(res.get("status"), int) or ("body" in req and "rawBody" in req):
            raise Bad(f"{name} step {i}: want a method, a path starting with /, a status, and body or rawBody")
    return ex


def differs(want, have, where="body"):
    """Where JSON value have differs from want ("" when it matches); the string "$any" in want matches any value."""
    if want == ANY:
        return ""
    if isinstance(want, dict):
        if not isinstance(have, dict) or set(want) != set(have):
            return f"{where}: keys {sorted(have) if isinstance(have, dict) else type(have).__name__}," \
                   f" want {sorted(want)}"
        return next((d for k in want if (d := differs(want[k], have[k], f"{where}.{k}"))), "")
    if isinstance(want, list):
        if not isinstance(have, list) or len(want) != len(have):
            return f"{where}: {json.dumps(have)}, want {json.dumps(want)}"
        return next((d for i, w in enumerate(want) if (d := differs(w, have[i], f"{where}[{i}]"))), "")
    if type(want) is not type(have) or want != have:
        return f"{where}: {json.dumps(have)}, want {json.dumps(want)}"
    return ""


def check_step(port, step):
    """The problems with one step's answer; [] when it matches."""
    req, res = step["request"], step["response"]
    headers = dict(req.get("headers", {}))
    body = None
    if "rawBody" in req:
        body = req["rawBody"].encode("utf-8")
    elif "body" in req:
        body = json.dumps(req["body"]).encode("utf-8")
        headers.setdefault("Content-Type", "application/json")
    status, got_headers, got = request(port, req["method"], req["path"], headers, body)
    problems = []
    if status != res["status"]:
        problems.append(f"status {status}, want {res['status']}")
    for key, value in res.get("headers", {}).items():
        values = got_headers.get(key.lower(), [])
        if value is None and values:
            problems.append(f"header {key} is {values}, want it absent")
        elif value is not None and not (value == ANY and values) and value not in values:
            problems.append(f"header {key} is {values or 'absent'}, want {value!r}")
    if "body" not in res:
        if got:
            problems.append(f"body {got[:200]!r}, want none")
    else:
        try:
            have = json.loads(got)
        except ValueError:
            problems.append(f"body is not JSON: {got[:200]!r}")
        else:
            if d := differs(res["body"], have):
                problems.append(d)
    return problems


def replay(args):
    files = sorted(glob.glob(os.path.join(args.examples, "*.json")))
    if not files:
        raise Bad(f"no examples in {args.examples}")
    examples = [(os.path.basename(f), load_example(f)) for f in files]
    build(args.serve)
    fails = 0
    for name, ex in examples:
        with Backend(args.serve, args.timeout, ex.get("settings")) as backend:
            for i, step in enumerate(ex["steps"], 1):
                where = f"{name} step {i} {step['request']['method']} {step['request']['path']}"
                problems = check_step(backend.port, step)
                if problems:
                    fails += 1
                    print(f"FAIL {where}: " + "; ".join(problems))
                else:
                    print(f"ok   {where} ({step['response']['status']})")
    if fails:
        print(f"backend: {fails} contract steps differ", file=sys.stderr)
        return 1
    print(f"backend: {len(examples)} contract examples replayed, every step matches")
    return 0


def run(args):
    if not args.command:
        raise Bad("run needs a command after --")
    build(args.serve)
    with Backend(args.serve, args.timeout) as backend:
        env = {**os.environ, "API_URL": f"http://{HOST}:{backend.port}"}
        code = subprocess.run(args.command, env=env, check=False).returncode
        if code != 0:
            print(backend.output(), file=sys.stderr)
        return code


def main(argv):
    p = argparse.ArgumentParser(prog="backend.py", description=__doc__.split("\n")[0])
    p.add_argument("mode", choices=("replay", "run"))
    p.add_argument("--serve", default=os.path.join(ROOT, "backend", "serve.sh"))
    p.add_argument("--timeout", type=float, default=120)
    p.add_argument("--examples", default=os.path.join(ROOT, "contract", "examples"))
    # The command after "--" is split off here: argparse's handling of "--" before a positional differs by version.
    rest = argv[1:]
    command = rest[rest.index("--") + 1:] if "--" in rest else []
    args = p.parse_args(rest[:rest.index("--")] if "--" in rest else rest)
    args.command = command
    try:
        return replay(args) if args.mode == "replay" else run(args)
    except Bad as e:
        print(f"backend: {e}", file=sys.stderr)
        return 2
    except Failed as e:
        print(f"backend: {e}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
