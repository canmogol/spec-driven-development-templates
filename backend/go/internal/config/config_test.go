package config

import (
	"reflect"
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
	want := Config{Addr: "127.0.0.1:8080", MaxNameLength: 64, ReadTimeout: 10 * time.Second,
		WriteTimeout: 10 * time.Second, IdleTimeout: 60 * time.Second,
		AllowedHosts: []string{"localhost", "127.0.0.1", "::1"}}
	if !reflect.DeepEqual(cfg, want) {
		t.Fatalf("got %+v, want %+v", cfg, want)
	}
}

func TestValuesFromTheEnvironment(t *testing.T) {
	cfg, err := Load(env(map[string]string{"HOST": "0.0.0.0", "PORT": "9000", "MAX_NAME_LENGTH": "5",
		"READ_TIMEOUT_SECONDS": "2", "WRITE_TIMEOUT_SECONDS": "3", "IDLE_TIMEOUT_SECONDS": "4",
		"ALLOWED_HOSTS": " App.Example.invalid ,10.0.0.5"}))
	if err != nil {
		t.Fatal(err)
	}
	if cfg.Addr != "0.0.0.0:9000" || cfg.MaxNameLength != 5 || cfg.ReadTimeout != 2*time.Second ||
		cfg.WriteTimeout != 3*time.Second || cfg.IdleTimeout != 4*time.Second ||
		!reflect.DeepEqual(cfg.AllowedHosts, []string{"app.example.invalid", "10.0.0.5"}) {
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
		{"READ_TIMEOUT_SECONDS": "0"}, {"READ_TIMEOUT_SECONDS": "301"}, {"WRITE_TIMEOUT_SECONDS": "0"},
		{"WRITE_TIMEOUT_SECONDS": "301"}, {"IDLE_TIMEOUT_SECONDS": "0"}, {"IDLE_TIMEOUT_SECONDS": "3601"},
	} {
		if _, err := Load(env(bad)); err == nil {
			t.Errorf("%v was accepted", bad)
		}
	}
}

func TestAnEmptySettingIsNotAnUnsetOne(t *testing.T) {
	for _, key := range []string{"HOST", "PORT", "MAX_NAME_LENGTH", "READ_TIMEOUT_SECONDS", "WRITE_TIMEOUT_SECONDS",
		"IDLE_TIMEOUT_SECONDS", "ALLOWED_HOSTS"} {
		_, err := Load(env(map[string]string{key: ""}))
		if err == nil || !strings.Contains(err.Error(), key+" is set but empty") {
			t.Errorf("%s=\"\": got %v", key, err)
		}
	}
}

func TestTimeoutRangeEnds(t *testing.T) {
	for key, ends := range map[string][2]string{"READ_TIMEOUT_SECONDS": {"1", "300"},
		"WRITE_TIMEOUT_SECONDS": {"1", "300"}, "IDLE_TIMEOUT_SECONDS": {"1", "3600"}} {
		for _, v := range ends {
			if _, err := Load(env(map[string]string{key: v})); err != nil {
				t.Errorf("%s=%s: %v", key, v, err)
			}
		}
	}
}

func TestAllowedHostsFollowHost(t *testing.T) {
	for host, want := range map[string][]string{
		"127.0.0.1": {"localhost", "127.0.0.1", "::1"},
		"10.0.0.5":  {"localhost", "127.0.0.1", "::1", "10.0.0.5"},
		"0:0::1":    {"localhost", "127.0.0.1", "::1"},
		"fd00::5":   {"localhost", "127.0.0.1", "::1", "fd00::5"},
		"0.0.0.0":   {"localhost", "127.0.0.1", "::1"},
		"::":        {"localhost", "127.0.0.1", "::1"},
	} {
		cfg, err := Load(env(map[string]string{"HOST": host}))
		if err != nil || !reflect.DeepEqual(cfg.AllowedHosts, want) {
			t.Errorf("HOST=%s: %v %v, want %v", host, cfg.AllowedHosts, err, want)
		}
	}
	cfg, err := Load(env(map[string]string{"HOST": "10.0.0.5", "ALLOWED_HOSTS": "app.example.invalid"}))
	if err != nil || !reflect.DeepEqual(cfg.AllowedHosts, []string{"app.example.invalid"}) {
		t.Errorf("a set ALLOWED_HOSTS replaces the default: %v %v", cfg.AllowedHosts, err)
	}
}

func TestAllowedHostsRefusesWhatNamesNoHost(t *testing.T) {
	for _, bad := range []string{"*", "0.0.0.0", "::", "localhost:8080", "[::1]", "fe80::1%eth0", "a,,b",
		"app.example.invalid.", "-x.example.invalid", "http://localhost", strings.Repeat("a,", 16) + "a",
		strings.Repeat("a.", 127) + "a"} {
		if _, err := Load(env(map[string]string{"ALLOWED_HOSTS": bad})); err == nil ||
			!strings.Contains(err.Error(), "ALLOWED_HOSTS") {
			t.Errorf("ALLOWED_HOSTS=%q: got %v", bad, err)
		}
	}
	if _, err := Load(env(map[string]string{"ALLOWED_HOSTS": strings.Repeat("a,", 15) + "a"})); err != nil {
		t.Errorf("16 hosts: %v", err)
	}
}
