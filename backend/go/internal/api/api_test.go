package api

import (
	"encoding/json"
	"errors"
	"net"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

// sample is the handler's options in these tests: names up to 5 characters, Host 127.0.0.1 as httptest sends it.
var sample = Options{MaxNameLength: 5, AllowedHosts: []string{"127.0.0.1"}}

func get(t *testing.T, path string) (int, map[string]string) {
	t.Helper()
	server := httptest.NewServer(New(sample))
	defer server.Close()
	res, err := server.Client().Get(server.URL + path)
	if err != nil {
		t.Fatal(err)
	}
	defer func() { _ = res.Body.Close() }()
	if got := res.Header.Get("Content-Type"); got != "application/json" {
		t.Fatalf("Content-Type %q", got)
	}
	var body map[string]string
	if err := json.NewDecoder(res.Body).Decode(&body); err != nil {
		t.Fatal(err)
	}
	return res.StatusCode, body
}

func TestHealth(t *testing.T) {
	status, body := get(t, "/health")
	if status != http.StatusOK || body["status"] != "ok" {
		t.Fatalf("%d %v", status, body)
	}
}

func TestHello(t *testing.T) {
	for path, want := range map[string]string{"/api/hello": "Hello, world!", "/api/hello?name=Ada": "Hello, Ada!"} {
		status, body := get(t, path)
		if status != http.StatusOK || body["message"] != want {
			t.Errorf("%s: %d %v", path, status, body)
		}
	}
}

func TestHelloRefusesBadNames(t *testing.T) {
	for _, path := range []string{"/api/hello?name=toolong", "/api/hello?name=a%00b", "/api/hello?name=%ff"} {
		status, body := get(t, path)
		if status != http.StatusBadRequest || body["error"] == "" {
			t.Errorf("%s: %d %v", path, status, body)
		}
	}
}

// do sends one request and returns the status, the Allow header and the JSON body; every answer must be JSON.
func do(t *testing.T, method, path string) (int, string, map[string]string) {
	t.Helper()
	server := httptest.NewServer(New(sample))
	defer server.Close()
	req, err := http.NewRequest(method, server.URL+path, strings.NewReader(""))
	if err != nil {
		t.Fatal(err)
	}
	client := server.Client()
	client.CheckRedirect = func(*http.Request, []*http.Request) error { return http.ErrUseLastResponse }
	res, err := client.Do(req)
	if err != nil {
		t.Fatal(err)
	}
	defer func() { _ = res.Body.Close() }()
	if got := res.Header.Get("Content-Type"); got != "application/json" {
		t.Fatalf("%s %s: Content-Type %q", method, path, got)
	}
	var body map[string]string
	if method != http.MethodHead {
		if err := json.NewDecoder(res.Body).Decode(&body); err != nil {
			t.Fatalf("%s %s: %v", method, path, err)
		}
	}
	return res.StatusCode, res.Header.Get("Allow"), body
}

func TestAMethodARouteDoesNotTakeIs405WithAllow(t *testing.T) {
	for _, path := range []string{"/health", "/api/hello"} {
		for _, method := range []string{http.MethodPost, http.MethodPut, http.MethodDelete, http.MethodHead} {
			status, allow, body := do(t, method, path)
			if status != http.StatusMethodNotAllowed || allow != "GET" {
				t.Errorf("%s %s: %d, Allow %q", method, path, status, allow)
			}
			if method != http.MethodHead && body["error"] != "This path takes only GET." {
				t.Errorf("%s %s: %v", method, path, body)
			}
		}
	}
}

func TestUnknownAndUncleanPathsAre404InJSON(t *testing.T) {
	for _, path := range []string{"/", "/nothing", "/api", "/api/", "/api/hello/", "/health/x", "/api//hello",
		"/api/./hello", "/api/x/../hello", "//health"} {
		status, _, body := do(t, http.MethodGet, path)
		if status != http.StatusNotFound || body["error"] != "There is nothing at this path." {
			t.Errorf("GET %s: %d %v", path, status, body)
		}
	}
}

// The Host header must name an allowed host, against DNS rebinding: 421 in the error shape on every path and method.
func TestHostHeader(t *testing.T) {
	server := httptest.NewServer(New(Options{MaxNameLength: 5, AllowedHosts: []string{"localhost", "127.0.0.1",
		"::1", "App.Example.invalid"}}))
	defer server.Close()
	_, port, _ := net.SplitHostPort(server.Listener.Addr().String())
	for _, host := range []string{"localhost", "localhost:" + port, "LOCALHOST:1", "127.0.0.1", "127.0.0.1:" + port,
		"[::1]:" + port, "[::1]", "[0:0::1]", "app.example.invalid", "APP.example.invalid:80"} {
		if status, body := doHost(t, server, http.MethodGet, "/health", host); status != http.StatusOK {
			t.Errorf("Host %q: %d %v", host, status, body)
		}
	}
	for _, host := range []string{"rebind.example.invalid", "rebind.example.invalid:" + port, "localhost.",
		"127.0.0.2", "[::ffff:127.0.0.1]", "0.0.0.0", "[fe80::1%25lo]", "app.example.invalid.", "127.0.0.1.nip.io",
		"localhost.rebind.example.invalid", "localhost:x"} {
		for _, req := range [][2]string{{"GET", "/health"}, {"GET", "/api/hello?name=Ada"}, {"POST", "/api/hello"},
			{"OPTIONS", "/health"}, {"GET", "/nothing"}, {"GET", "/api//hello"}} {
			status, body := doHost(t, server, req[0], req[1], host)
			if status != http.StatusMisdirectedRequest || body["error"] == "" || len(body) != 1 {
				t.Errorf("Host %q %s %s: %d %v", host, req[0], req[1], status, body)
			}
		}
	}
	none := httptest.NewServer(New(Options{MaxNameLength: 5}))
	defer none.Close()
	if status, _ := doHost(t, none, http.MethodGet, "/health", "127.0.0.1"); status != http.StatusMisdirectedRequest {
		t.Fatalf("no allowed hosts: %d", status)
	}
}

// doHost sends one request with the given Host header and returns the status and the JSON body.
func doHost(t *testing.T, server *httptest.Server, method, path, host string) (int, map[string]string) {
	t.Helper()
	req, err := http.NewRequest(method, server.URL+path, http.NoBody)
	if err != nil {
		t.Fatal(err)
	}
	req.Host = host
	res, err := server.Client().Do(req)
	if err != nil {
		t.Fatal(err)
	}
	defer func() { _ = res.Body.Close() }()
	if got := res.Header.Get("Content-Type"); got != "application/json" {
		t.Fatalf("Host %q %s %s: Content-Type %q", host, method, path, got)
	}
	var body map[string]string
	if err := json.NewDecoder(res.Body).Decode(&body); err != nil {
		t.Fatal(err)
	}
	return res.StatusCode, body
}

func TestGreetingAtTheLimit(t *testing.T) {
	if got, err := Greeting(strings.Repeat("é", 5), 5); err != nil || got != "Hello, ééééé!" {
		t.Fatalf("%q %v", got, err)
	}
	if _, err := Greeting(strings.Repeat("é", 6), 5); !errors.Is(err, ErrBadName) {
		t.Fatalf("six characters: %v", err)
	}
}

// FuzzGreeting runs its seeds (and testdata/fuzz/FuzzGreeting) in every go test; the nightly workflow fuzzes it.
func FuzzGreeting(f *testing.F) {
	for _, seed := range []string{"", "Ada", "a\x00b", "\xff", strings.Repeat("x", 65), "名前"} {
		f.Add(seed)
	}
	f.Fuzz(func(t *testing.T, name string) {
		got, err := Greeting(name, 64)
		if err != nil {
			if !errors.Is(err, ErrBadName) || got != "" {
				t.Fatalf("%q: %q %v", name, got, err)
			}
			return
		}
		if !strings.HasPrefix(got, "Hello, ") || !strings.HasSuffix(got, "!") {
			t.Fatalf("%q: %q", name, got)
		}
	})
}
