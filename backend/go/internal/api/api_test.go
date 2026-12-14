package api

import (
	"encoding/json"
	"errors"
	"net/http"
	"net/http/httptest"
	"strings"
	"testing"
)

func get(t *testing.T, path string) (int, map[string]string) {
	t.Helper()
	server := httptest.NewServer(New(5))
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
	server := httptest.NewServer(New(5))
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
