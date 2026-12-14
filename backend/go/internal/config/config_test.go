package config

import (
	"strings"
	"testing"
	"time"
)

func env(values map[string]string) Lookup {
	return func(key string) (string, bool) {
		v, ok := values[key]
		return v, ok
	}
}

func TestDefaults(t *testing.T) {
	cfg, err := Load(env(nil))
	if err != nil {
		t.Fatal(err)
	}
	want := Config{Addr: "127.0.0.1:8080", MaxNameLength: 64, ReadTimeout: 10 * time.Second}
	if cfg != want {
		t.Fatalf("got %+v, want %+v", cfg, want)
	}
}

func TestValuesFromTheEnvironment(t *testing.T) {
	cfg, err := Load(env(map[string]string{"HOST": "0.0.0.0", "PORT": "9000", "MAX_NAME_LENGTH": "5",
		"READ_TIMEOUT_SECONDS": "2"}))
	if err != nil {
		t.Fatal(err)
	}
	if cfg.Addr != "0.0.0.0:9000" || cfg.MaxNameLength != 5 || cfg.ReadTimeout != 2*time.Second {
		t.Fatalf("got %+v", cfg)
	}
}

func TestHostIsAnIPAddress(t *testing.T) {
	for raw, want := range map[string]string{"::": "[::]:8080", "::1": "[::1]:8080", "10.0.0.5": "10.0.0.5:8080"} {
		cfg, err := Load(env(map[string]string{"HOST": raw}))
		if err != nil || cfg.Addr != want {
			t.Errorf("HOST=%s: got %q, %v; want %q", raw, cfg.Addr, err, want)
		}
	}
	for _, bad := range []string{"localhost", "example.invalid", "256.0.0.1", "1.2.3", "fe80::1%eth0", " 127.0.0.1"} {
		if _, err := Load(env(map[string]string{"HOST": bad})); err == nil {
			t.Errorf("HOST=%q was accepted", bad)
		}
	}
}

func TestLimitsCannotBeTurnedOff(t *testing.T) {
	for _, bad := range []map[string]string{
		{"PORT": "0"}, {"PORT": "x"}, {"MAX_NAME_LENGTH": "0"}, {"MAX_NAME_LENGTH": "-1"},
		{"READ_TIMEOUT_SECONDS": "0"}, {"READ_TIMEOUT_SECONDS": "100000"},
	} {
		if _, err := Load(env(bad)); err == nil {
			t.Errorf("%v was accepted", bad)
		}
	}
}

func TestAnEmptySettingIsNotAnUnsetOne(t *testing.T) {
	for _, key := range []string{"HOST", "PORT", "MAX_NAME_LENGTH", "READ_TIMEOUT_SECONDS"} {
		_, err := Load(env(map[string]string{key: ""}))
		if err == nil || !strings.Contains(err.Error(), key+" is set but empty") {
			t.Errorf("%s=\"\": got %v", key, err)
		}
	}
}
