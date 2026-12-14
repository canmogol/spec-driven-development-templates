// Package config is the one place that reads the environment. Every limit has a default here and can be changed,
// never turned off.
package config

import (
	"fmt"
	"net"
	"net/netip"
	"os"
	"strconv"
	"time"
)

// Config holds the server's settings.
type Config struct {
	// Addr is the address the server listens on: HOST (an IP address, default 127.0.0.1, so only this machine can
	// reach it; a container sets 0.0.0.0) and PORT (default 8080).
	Addr string
	// MaxNameLength is the longest name /api/hello accepts, in characters, from MAX_NAME_LENGTH (default 64).
	MaxNameLength int
	// ReadTimeout bounds reading a whole request, from READ_TIMEOUT_SECONDS (default 10).
	ReadTimeout time.Duration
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
	host, err := address(lookup, "HOST", "127.0.0.1")
	if err != nil {
		return Config{}, err
	}
	port, err := number(lookup, "PORT", 8080, 1, 65535)
	if err != nil {
		return Config{}, err
	}
	maxName, err := number(lookup, "MAX_NAME_LENGTH", 64, 1, 1024)
	if err != nil {
		return Config{}, err
	}
	timeout, err := number(lookup, "READ_TIMEOUT_SECONDS", 10, 1, 300)
	if err != nil {
		return Config{}, err
	}
	return Config{
		Addr:          net.JoinHostPort(host, strconv.Itoa(port)),
		MaxNameLength: maxName,
		ReadTimeout:   time.Duration(timeout) * time.Second,
	}, nil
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
