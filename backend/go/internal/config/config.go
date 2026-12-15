// Package config is the one place that reads the environment. Every limit has a default here and can be changed,
// never turned off.
package config

import (
	"fmt"
	"net"
	"net/netip"
	"os"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"time"
)

// DefaultHost and DefaultPort are where the server listens unless HOST and PORT say otherwise. Tests of other parts
// that need them read these const lines, not the code that uses them.
const (
	DefaultHost = "127.0.0.1"
	DefaultPort = 8080
)

// LoopbackHosts are the names a client on this machine sends in Host; ALLOWED_HOSTS defaults to them plus HOST.
var LoopbackHosts = []string{"localhost", "127.0.0.1", "::1"}

// MaxAllowedHosts bounds the ALLOWED_HOSTS list.
const MaxAllowedHosts = 16

// Config holds the server's settings.
type Config struct {
	// Addr is the address the server listens on: HOST (an IP address, default 127.0.0.1, so only this machine can
	// reach it; a container sets 0.0.0.0) and PORT (default 8080).
	Addr string
	// MaxNameLength is the longest name /api/hello accepts, in characters, from MAX_NAME_LENGTH (default 64).
	MaxNameLength int
	// ReadTimeout bounds reading a whole request, from READ_TIMEOUT_SECONDS (default 10).
	ReadTimeout time.Duration
	// WriteTimeout bounds handling a request and writing its answer, from WRITE_TIMEOUT_SECONDS (default 10).
	WriteTimeout time.Duration
	// IdleTimeout bounds how long a kept-alive connection waits for its next request, from IDLE_TIMEOUT_SECONDS
	// (default 60).
	IdleTimeout time.Duration
	// AllowedHosts are the names and addresses a request's Host may name, without a port, from ALLOWED_HOSTS
	// (default LoopbackHosts plus HOST, unless HOST is every interface). Host names are in lower case, IP addresses
	// as netip prints them.
	AllowedHosts []string
}

// Lookup reads one setting: its value, and whether it is set at all (os.LookupEnv). Telling an unset setting from
// an empty one lets a list setting be set to empty on purpose.
type Lookup func(key string) (string, bool)

// FromEnv reads the settings from the process environment.
func FromEnv() (Config, error) {
	return Load(os.LookupEnv)
}

// Load reads the settings through lookup, so tests can pass their own values. An unset setting takes its default; a
// setting that is set but empty is refused, so HOST=$TYPO doesn't quietly mean the default.
func Load(lookup Lookup) (Config, error) {
	host, err := address(lookup, "HOST", DefaultHost)
	if err != nil {
		return Config{}, err
	}
	port, err := number(lookup, "PORT", DefaultPort, 1, 65535)
	if err != nil {
		return Config{}, err
	}
	maxName, err := number(lookup, "MAX_NAME_LENGTH", 64, 1, 1024)
	if err != nil {
		return Config{}, err
	}
	var read, write, idle int
	for _, s := range []struct {
		key                       string
		fallback, lowest, highest int
		into                      *int
	}{
		{"READ_TIMEOUT_SECONDS", 10, 1, 300, &read},
		{"WRITE_TIMEOUT_SECONDS", 10, 1, 300, &write},
		{"IDLE_TIMEOUT_SECONDS", 60, 1, 3600, &idle},
	} {
		if *s.into, err = number(lookup, s.key, s.fallback, s.lowest, s.highest); err != nil {
			return Config{}, err
		}
	}
	hosts, err := allowedHosts(lookup, host)
	if err != nil {
		return Config{}, err
	}
	return Config{
		Addr:          net.JoinHostPort(host, strconv.Itoa(port)),
		MaxNameLength: maxName,
		ReadTimeout:   time.Duration(read) * time.Second,
		WriteTimeout:  time.Duration(write) * time.Second,
		IdleTimeout:   time.Duration(idle) * time.Second,
		AllowedHosts:  hosts,
	}, nil
}

// hostName is a DNS name: labels of letters, digits and inner hyphens, joined by dots, no trailing dot.
var hostName = regexp.MustCompile(`^[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(\.[a-zA-Z0-9]([a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*$`)

// allowedHosts reads ALLOWED_HOSTS: a comma-separated list of host names or IP addresses, without ports. Unset, it
// is LoopbackHosts plus host, unless host is every interface (0.0.0.0, ::), which names no one host. An address for
// every interface is refused in the list too: it would name no host a client sends.
func allowedHosts(lookup Lookup, host string) ([]string, error) {
	raw, ok, err := value(lookup, "ALLOWED_HOSTS")
	if err != nil {
		return nil, err
	}
	if !ok {
		hosts := slices.Clone(LoopbackHosts)
		if addr := netip.MustParseAddr(host); !addr.IsUnspecified() {
			hosts = appendHost(hosts, host)
		}
		return hosts, nil
	}
	parts := strings.Split(raw, ",")
	if len(parts) > MaxAllowedHosts {
		return nil, fmt.Errorf("ALLOWED_HOSTS: %d hosts; want at most %d", len(parts), MaxAllowedHosts)
	}
	var hosts []string
	for _, part := range parts {
		h := strings.TrimSpace(part)
		addr, err := netip.ParseAddr(h)
		switch {
		case err == nil && addr.Zone() != "", err != nil && (len(h) > 253 || !hostName.MatchString(h)):
			return nil, fmt.Errorf("ALLOWED_HOSTS: %q: want a host name or an IP address, without a port", h)
		case err == nil && addr.IsUnspecified():
			return nil, fmt.Errorf("ALLOWED_HOSTS: %q names every address; list the names clients use", h)
		}
		hosts = appendHost(hosts, h)
	}
	return hosts, nil
}

// appendHost adds h in its canonical form (lower case; an IP address as netip prints it) unless it is there.
func appendHost(hosts []string, h string) []string {
	h = strings.ToLower(h)
	if addr, err := netip.ParseAddr(h); err == nil {
		h = addr.String()
	}
	if slices.Contains(hosts, h) {
		return hosts
	}
	return append(hosts, h)
}

// value is a setting's raw text, or ok false when it is unset; set and empty is an error.
func value(lookup Lookup, key string) (raw string, ok bool, err error) {
	raw, ok = lookup(key)
	if ok && raw == "" {
		return "", false, fmt.Errorf("%s is set but empty: unset it for the default, or give a value", key)
	}
	return raw, ok, nil
}

func address(lookup Lookup, key, fallback string) (string, error) {
	raw, ok, err := value(lookup, key)
	if err != nil || !ok {
		return fallback, err
	}
	ip, err := netip.ParseAddr(raw)
	if err != nil || ip.Zone() != "" {
		return "", fmt.Errorf("%s=%q: want an IP address (127.0.0.1, 0.0.0.0, ::)", key, raw)
	}
	return ip.String(), nil
}

func number(lookup Lookup, key string, fallback, lowest, highest int) (int, error) {
	raw, ok, err := value(lookup, key)
	if err != nil || !ok {
		return fallback, err
	}
	n, err := strconv.Atoi(raw)
	if err != nil || n < lowest || n > highest {
		return 0, fmt.Errorf("%s=%q: want a whole number from %d to %d", key, raw, lowest, highest)
	}
	return n, nil
}
