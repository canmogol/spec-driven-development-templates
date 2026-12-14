// Package api is the HTTP API: GET /health and GET /api/hello?name=X, every answer JSON, errors included. A route
// answers a method it doesn't take with 405 and Allow, an unknown path is 404, and a path that isn't in clean form
// (/api//hello, /api/./hello) is 404 too, where http.ServeMux would answer in plain text or redirect.
package api

import (
	"encoding/json"
	"errors"
	"net/http"
	"path"
	"strings"
	"unicode"
	"unicode/utf8"
)

// ErrBadName is returned for a name that is too long or holds control characters.
var ErrBadName = errors.New("name must be 1 to the configured number of printable characters")

// Greeting returns the greeting for name ("world" when it is empty), or ErrBadName.
func Greeting(name string, maxLength int) (string, error) {
	if name == "" {
		name = "world"
	}
	if !utf8.ValidString(name) || utf8.RuneCountInString(name) > maxLength {
		return "", ErrBadName
	}
	if strings.IndexFunc(name, func(r rune) bool { return !unicode.IsPrint(r) }) >= 0 {
		return "", ErrBadName
	}
	return "Hello, " + name + "!", nil
}

// New returns the API's handler. Add an endpoint as a route: mux.Handle(path, route{{method, handler}, ...}).
func New(maxNameLength int) http.Handler {
	mux := http.NewServeMux()
	mux.Handle("/health", route{{http.MethodGet, func(w http.ResponseWriter, _ *http.Request) {
		write(w, http.StatusOK, map[string]string{"status": "ok"})
	}}})
	mux.Handle("/api/hello", route{{http.MethodGet, func(w http.ResponseWriter, r *http.Request) {
		message, err := Greeting(r.URL.Query().Get("name"), maxNameLength)
		if err != nil {
			writeError(w, http.StatusBadRequest, err.Error())
			return
		}
		write(w, http.StatusOK, map[string]string{"message": message})
	}}})
	mux.HandleFunc("/", func(w http.ResponseWriter, _ *http.Request) {
		writeError(w, http.StatusNotFound, "There is nothing at this path.")
	})
	return clean(mux)
}

// route sends a request to the handler for its method, or answers 405 with Allow, in JSON. Register paths with
// mux.Handle(path, route{...}), not "GET /path" patterns, whose 405 is plain text.
type route []struct {
	method string
	handle http.HandlerFunc
}

func (rt route) ServeHTTP(w http.ResponseWriter, r *http.Request) {
	methods := make([]string, 0, len(rt))
	for _, m := range rt {
		if m.method == r.Method {
			m.handle(w, r)
			return
		}
		methods = append(methods, m.method)
	}
	allow := strings.Join(methods, ", ")
	w.Header().Set("Allow", allow)
	writeError(w, http.StatusMethodNotAllowed, "This path takes only "+allow+".")
}

// clean answers 404 for a path that isn't in clean form, where ServeMux would answer with a plain-text redirect.
func clean(next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		p := r.URL.Path
		if p == "" || p[0] != '/' || (path.Clean(p) != p && path.Clean(p)+"/" != p) {
			writeError(w, http.StatusNotFound, "There is nothing at this path.")
			return
		}
		next.ServeHTTP(w, r)
	})
}

func writeError(w http.ResponseWriter, status int, message string) {
	write(w, status, map[string]string{"error": message})
}

func write(w http.ResponseWriter, status int, body map[string]string) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	// The client may have gone; there is nobody left to tell.
	_ = json.NewEncoder(w).Encode(body)
}
