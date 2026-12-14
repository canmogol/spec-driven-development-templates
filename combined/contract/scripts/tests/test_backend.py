"""Cases for scripts/backend.py, against a stand-in for backend/serve.sh (a small Python HTTP server)."""
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

SCRIPT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend.py")

# The stand-in: `build` and `run` like backend/serve.sh. STUB in its environment picks a misbehaviour.
SERVE = textwrap.dedent('''\
    #!{python}
    import json, os, sys, time
    from http.server import BaseHTTPRequestHandler, HTTPServer
    from urllib.parse import parse_qs, urlsplit
    mode = os.environ.get("STUB", "")
    if sys.argv[1] == "build":
        sys.exit(4 if mode == "build-fails" else 0)
    if mode == "exits":
        print("cannot start: port taken")
        sys.exit(3)
    if mode == "silent":
        time.sleep(60)
    limit = int(os.environ.get("MAX_NAME_LENGTH", "64"))
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass
        def answer(self, status, body, extra=None):
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            for k, v in (extra or {{}}).items():
                self.send_header(k, v)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        def do_GET(self):
            url = urlsplit(self.path)
            if url.path == "/health":
                self.answer(200, {{"status": "ok"}})
            elif url.path == "/api/hello":
                name = parse_qs(url.query).get("name", ["world"])[0]
                if len(name) > limit:
                    self.answer(400, {{"error": "too long"}})
                else:
                    self.answer(200, {{"message": "Hello, " + name + "!"}}, {{"X-Seen": os.environ["PORT"]}})
            else:
                self.answer(404, {{"error": "There is nothing at this path."}})
        def do_POST(self):
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length)
            self.answer(200, {{"type": self.headers.get("Content-Type"), "echo": body.decode()}})
    HTTPServer((os.environ["HOST"], int(os.environ["PORT"])), Handler).serve_forever()
''')

HEALTH = {"description": "health", "steps": [
    {"request": {"method": "GET", "path": "/health"},
     "response": {"status": 200, "headers": {"Content-Type": "application/json"}, "body": {"status": "ok"}}}]}


def step(path, status, answer, want_headers=None, method="GET", **request):
    response = {"status": status, "body": answer}
    if want_headers is not None:
        response["headers"] = want_headers
    return {"request": {"method": method, "path": path, **request}, "response": response}


class BackendTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.serve = os.path.join(self.dir.name, "serve")
        with open(self.serve, "w", encoding="utf-8") as f:
            f.write(SERVE.format(python=sys.executable))
        os.chmod(self.serve, 0o755)
        self.examples = os.path.join(self.dir.name, "examples")
        os.makedirs(self.examples)

    def example(self, name, data):
        with open(os.path.join(self.examples, name), "w", encoding="utf-8") as f:
            f.write(data if isinstance(data, str) else json.dumps(data))

    def backend(self, *args, env=None):
        p = subprocess.run([sys.executable, "-I", SCRIPT, *args[:1], "--serve", self.serve, "--timeout", "5",
                            "--examples", self.examples, *args[1:]],
                           capture_output=True, text=True, check=False, env={**os.environ, **(env or {})},
                           timeout=60)
        return p.returncode, p.stdout + p.stderr

    def test_matching_examples_pass(self):
        self.example("health.json", HEALTH)
        self.example("hello.json", {"description": "hello", "steps": [
            step("/api/hello?name=Ada", 200, {"message": "Hello, Ada!"}, {"X-Seen": "$any", "Allow": None}),
            step("/api/hello", 200, {"message": "$any"}),
            step("/api/nothing", 404, {"error": "There is nothing at this path."})]})
        code, out = self.backend("replay")
        self.assertEqual(0, code, out)
        self.assertIn("ok   health.json step 1 GET /health (200)", out)
        self.assertIn("ok   hello.json step 3 GET /api/nothing (404)", out)
        self.assertIn("2 contract examples replayed, every step matches", out)

    def test_each_kind_of_difference_fails(self):
        self.example("bad.json", {"description": "differences", "steps": [
            step("/health", 201, {"status": "ok"}),
            step("/health", 200, {"status": "ok"}, {"Content-Type": "text/plain"}),
            step("/health", 200, {"status": "ok"}, {"Content-Type": None}),
            step("/health", 200, {"status": "down"}),
            step("/health", 200, {"status": "ok", "extra": 1}),
            step("/health", 200, {"status": "ok"}, {"X-Missing": "1"})]})
        code, out = self.backend("replay")
        self.assertEqual(1, code, out)
        self.assertIn("step 1 GET /health: status 200, want 201", out)
        self.assertIn("step 2 GET /health: header Content-Type is ['application/json'], want 'text/plain'", out)
        self.assertIn("step 3 GET /health: header Content-Type is ['application/json'], want it absent", out)
        self.assertIn('step 4 GET /health: body.status: "ok", want "down"', out)
        self.assertIn("step 5 GET /health: body: keys ['status'], want ['extra', 'status']", out)
        self.assertIn("step 6 GET /health: header X-Missing is absent, want '1'", out)
        self.assertIn("6 contract steps differ", out)

    def test_settings_reach_a_new_backend_for_each_example(self):
        self.example("a-short.json", {"description": "short names", "settings": {"MAX_NAME_LENGTH": "2"}, "steps": [
            step("/api/hello?name=Ada", 400, {"error": "$any"})]})
        self.example("b-default.json", {"description": "default limit", "steps": [
            step("/api/hello?name=Ada", 200, {"message": "Hello, Ada!"})]})
        code, out = self.backend("replay")
        self.assertEqual(0, code, out)

    def test_request_bodies_json_and_raw(self):
        self.example("post.json", {"description": "bodies", "steps": [
            step("/echo", 200, {"type": "application/json", "echo": '{"title": "x"}'}, method="POST",
                 body={"title": "x"}),
            step("/echo", 200, {"type": "text/plain", "echo": "not json"}, method="POST", rawBody="not json",
                 headers={"Content-Type": "text/plain"})]})
        code, out = self.backend("replay")
        self.assertEqual(0, code, out)

    def test_malformed_examples_are_refused_before_anything_starts(self):
        for bad in ("{", {"steps": []}, {"description": "x", "steps": [{"request": {}}]},
                    {"description": "x", "extra": 1, "steps": [step("/health", 200, {})]},
                    {"description": "x", "steps": [step("health", 200, {})]},
                    {"description": "x", "settings": {"N": 1}, "steps": [step("/health", 200, {})]}):
            with self.subTest(bad=bad):
                self.example("bad.json", bad)
                code, out = self.backend("replay", env={"STUB": "build-fails"})
                self.assertEqual(2, code, out)
                self.assertNotIn("build failed", out)

    def test_no_examples_is_an_error(self):
        code, out = self.backend("replay")
        self.assertEqual(2, code, out)
        self.assertIn("no examples in", out)

    def test_a_failed_build_stops_the_run(self):
        self.example("health.json", HEALTH)
        code, out = self.backend("replay", env={"STUB": "build-fails"})
        self.assertEqual(1, code, out)
        self.assertIn("build failed (exit 4)", out)

    def test_a_backend_that_exits_is_reported_with_its_output(self):
        self.example("health.json", HEALTH)
        code, out = self.backend("replay", env={"STUB": "exits"})
        self.assertEqual(1, code, out)
        self.assertIn("the backend exited before it answered (exit 3)", out)
        self.assertIn("cannot start: port taken", out)

    def test_a_backend_that_never_answers_times_out(self):
        self.example("health.json", HEALTH)
        code, out = self.backend("replay", "--timeout", "1", env={"STUB": "silent"})
        self.assertEqual(1, code, out)
        self.assertIn("didn't answer GET /health within 1.0 s", out)

    def test_run_gives_the_command_the_url_and_its_exit_code(self):
        probe = ("import os, sys, urllib.request\n"
                 "url = os.environ['API_URL']\n"
                 "assert url.startswith('http://127.0.0.1:'), url\n"
                 "opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))\n"
                 "body = opener.open(url + '/health').read()\n"
                 "print('saw', body.decode())\n"
                 "sys.exit(int(sys.argv[1]))\n")
        code, out = self.backend("run", "--", sys.executable, "-c", probe, "0")
        self.assertEqual(0, code, out)
        self.assertIn('saw {"status": "ok"}', out)
        code, out = self.backend("run", "--", sys.executable, "-c", probe, "5")
        self.assertEqual(5, code, out)

    def test_run_needs_a_command(self):
        code, out = self.backend("run")
        self.assertEqual(2, code, out)
        self.assertIn("run needs a command", out)


if __name__ == "__main__":
    unittest.main()
