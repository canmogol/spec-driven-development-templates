//! The backend's settings, and the one place that reads the environment. Every limit has a default and a range: it
//! can be changed, never turned off.

use std::fmt;
use std::net::{IpAddr, Ipv4Addr};
use std::time::Duration;

/// The names a client on this machine sends in `Host`; `ALLOWED_HOSTS` defaults to them plus `HOST`.
pub const LOOPBACK_HOSTS: [&str; 3] = ["localhost", "127.0.0.1", "::1"];

/// The most names `ALLOWED_HOSTS` takes.
pub const MAX_ALLOWED_HOSTS: usize = 16;

/// The server's settings.
#[derive(Debug, Clone, PartialEq, Eq)]
pub struct Config {
    /// Address to listen on, from `HOST`: an IP address, default 127.0.0.1 so only this machine reaches the sample (it
    /// has no authentication); a container sets 0.0.0.0.
    pub host: IpAddr,
    /// Port to listen on, from `PORT` (default 8080).
    pub port: u16,
    /// Longest name `/api/hello` accepts, in characters, from `MAX_NAME_LENGTH` (default 64).
    pub max_name_length: usize,
    /// How long a request's headers may take, counted from when the connection waits for one (so an idle kept-alive
    /// connection too), from `READ_TIMEOUT_SECONDS` (default 10, 1–300).
    pub read_timeout: Duration,
    /// How long handling a request may take, and how long a write may wait for the client, from
    /// `WRITE_TIMEOUT_SECONDS` (default 10, 1–300).
    pub write_timeout: Duration,
    /// The names and addresses a request's `Host` may name, without a port, from `ALLOWED_HOSTS` (comma-separated;
    /// default [`LOOPBACK_HOSTS`] plus `HOST`, unless `HOST` is every interface). Host names in lower case, IP
    /// addresses as Rust prints them.
    pub allowed_hosts: Vec<String>,
}

/// A setting outside its range.
#[derive(Debug, PartialEq, Eq)]
pub struct BadSetting(String);

impl fmt::Display for BadSetting {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        f.write_str(&self.0)
    }
}

impl std::error::Error for BadSetting {}

impl Config {
    /// Reads the settings from the process environment.
    ///
    /// # Errors
    /// A value outside its range, or a setting that is set but empty.
    pub fn from_env() -> Result<Self, BadSetting> {
        // The one owner of environment reads (clippy.toml).
        #[allow(clippy::disallowed_methods)]
        Self::load(|key| std::env::var(key).ok())
    }

    /// Reads the settings through `get`, so tests can pass their own values. An unset setting takes its default; one
    /// that is set but empty is refused, so `HOST=$TYPO` can't quietly mean the default.
    ///
    /// # Errors
    /// A value outside its range, or a setting that is set but empty.
    pub fn load(get: impl Fn(&str) -> Option<String>) -> Result<Self, BadSetting> {
        let port = whole(&get, "PORT", 8080, 1, 65_535)?;
        let host = address(&get, "HOST", IpAddr::V4(Ipv4Addr::LOCALHOST))?;
        Ok(Self {
            host,
            port: u16::try_from(port).map_err(|_| BadSetting(format!("PORT={port}: out of range")))?,
            max_name_length: whole(&get, "MAX_NAME_LENGTH", 64, 1, 1024)?,
            read_timeout: seconds(&get, "READ_TIMEOUT_SECONDS", 10, 300)?,
            write_timeout: seconds(&get, "WRITE_TIMEOUT_SECONDS", 10, 300)?,
            allowed_hosts: allowed_hosts(&get, host)?,
        })
    }
}

/// A setting's raw text, or `None` when it is unset; set and empty is an error.
fn value(get: &impl Fn(&str) -> Option<String>, key: &str) -> Result<Option<String>, BadSetting> {
    match get(key) {
        Some(raw) if raw.is_empty() => Err(BadSetting(format!(
            "{key} is set but empty: unset it for the default, or give a value"
        ))),
        other => Ok(other),
    }
}

fn address(get: &impl Fn(&str) -> Option<String>, key: &str, fallback: IpAddr) -> Result<IpAddr, BadSetting> {
    match value(get, key)? {
        None => Ok(fallback),
        Some(raw) => raw
            .parse::<IpAddr>()
            .map_err(|_| BadSetting(format!("{key}={raw:?}: want an IP address (127.0.0.1, 0.0.0.0, ::)"))),
    }
}

fn whole(
    get: &impl Fn(&str) -> Option<String>,
    key: &str,
    fallback: usize,
    lowest: usize,
    highest: usize,
) -> Result<usize, BadSetting> {
    match value(get, key)? {
        None => Ok(fallback),
        Some(raw) => raw
            .parse::<usize>()
            .ok()
            .filter(|n| (lowest..=highest).contains(n))
            .ok_or_else(|| BadSetting(format!("{key}={raw:?}: want a whole number from {lowest} to {highest}"))),
    }
}

fn seconds(
    get: &impl Fn(&str) -> Option<String>,
    key: &str,
    fallback: usize,
    highest: usize,
) -> Result<Duration, BadSetting> {
    let n = whole(get, key, fallback, 1, highest)?;
    u64::try_from(n)
        .map(Duration::from_secs)
        .map_err(|_| BadSetting(format!("{key}={n}: out of range")))
}

/// A host name: DNS labels of letters, digits and inner hyphens, joined by dots, with no trailing dot.
fn is_host_name(raw: &str) -> bool {
    raw.len() <= 253
        && raw.split('.').all(|label| {
            (1..=63).contains(&label.len())
                && label.bytes().all(|b| b.is_ascii_alphanumeric() || b == b'-')
                && !label.starts_with('-')
                && !label.ends_with('-')
        })
}

/// `ALLOWED_HOSTS`: host names or IP addresses, without ports. Unset, it is [`LOOPBACK_HOSTS`] plus `host`, unless
/// `host` is every interface (0.0.0.0, ::), which names no one host; such an address is refused in the list too.
fn allowed_hosts(get: &impl Fn(&str) -> Option<String>, host: IpAddr) -> Result<Vec<String>, BadSetting> {
    let mut hosts: Vec<String> = Vec::new();
    let mut add = |h: String| {
        if !hosts.contains(&h) {
            hosts.push(h);
        }
    };
    let Some(raw) = value(get, "ALLOWED_HOSTS")? else {
        for h in LOOPBACK_HOSTS {
            add(h.to_owned());
        }
        if !host.is_unspecified() {
            add(host.to_string());
        }
        return Ok(hosts);
    };
    let parts: Vec<&str> = raw.split(',').map(str::trim).collect();
    if parts.len() > MAX_ALLOWED_HOSTS {
        return Err(BadSetting(format!(
            "ALLOWED_HOSTS: {} hosts; want at most {MAX_ALLOWED_HOSTS}",
            parts.len()
        )));
    }
    for part in parts {
        let h = match part.parse::<IpAddr>() {
            Ok(ip) if ip.is_unspecified() => {
                return Err(BadSetting(format!(
                    "ALLOWED_HOSTS: {part:?} names every address; list the names clients use"
                )));
            }
            Ok(ip) => ip.to_string(),
            Err(_) if is_host_name(part) => part.to_ascii_lowercase(),
            Err(_) => {
                return Err(BadSetting(format!(
                    "ALLOWED_HOSTS: {part:?}: want a host name or an IP address, without a port"
                )));
            }
        };
        add(h);
    }
    Ok(hosts)
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::HashMap;

    fn hosts(names: &[&str]) -> Vec<String> {
        names.iter().map(|h| (*h).to_owned()).collect()
    }

    fn load(pairs: &[(&str, &str)]) -> Result<Config, BadSetting> {
        let map: HashMap<String, String> = pairs.iter().map(|(k, v)| ((*k).to_owned(), (*v).to_owned())).collect();
        Config::load(|key| map.get(key).cloned())
    }

    #[test]
    fn defaults() {
        assert_eq!(
            load(&[]),
            Ok(Config {
                host: IpAddr::V4(Ipv4Addr::LOCALHOST),
                port: 8080,
                max_name_length: 64,
                read_timeout: Duration::from_secs(10),
                write_timeout: Duration::from_secs(10),
                allowed_hosts: hosts(&LOOPBACK_HOSTS),
            })
        );
    }

    #[test]
    fn values_from_the_environment() {
        assert_eq!(
            load(&[
                ("HOST", "0.0.0.0"),
                ("PORT", "9000"),
                ("MAX_NAME_LENGTH", "5"),
                ("READ_TIMEOUT_SECONDS", "2"),
                ("WRITE_TIMEOUT_SECONDS", "3"),
                ("ALLOWED_HOSTS", " App.Example.invalid ,10.0.0.5"),
            ]),
            Ok(Config {
                host: IpAddr::V4(Ipv4Addr::UNSPECIFIED),
                port: 9000,
                max_name_length: 5,
                read_timeout: Duration::from_secs(2),
                write_timeout: Duration::from_secs(3),
                allowed_hosts: hosts(&["app.example.invalid", "10.0.0.5"]),
            })
        );
    }

    #[test]
    fn host_is_an_ip_address() {
        for good in ["::", "::1", "10.0.0.5"] {
            assert_eq!(
                load(&[("HOST", good)]).map(|c| c.host.to_string()),
                Ok(good.to_owned()),
                "{good}"
            );
        }
        for bad in [
            "localhost",
            "example.invalid",
            "256.0.0.1",
            "1.2.3",
            " 127.0.0.1",
            "fe80::1%eth0",
        ] {
            assert!(load(&[("HOST", bad)]).is_err(), "{bad:?} was accepted");
        }
    }

    #[test]
    fn limits_cannot_be_turned_off() {
        for bad in [
            ("PORT", "0"),
            ("PORT", "x"),
            ("PORT", "70000"),
            ("MAX_NAME_LENGTH", "0"),
            ("MAX_NAME_LENGTH", "-1"),
            ("READ_TIMEOUT_SECONDS", "0"),
            ("READ_TIMEOUT_SECONDS", "301"),
            ("WRITE_TIMEOUT_SECONDS", "0"),
            ("WRITE_TIMEOUT_SECONDS", "301"),
        ] {
            assert!(load(&[bad]).is_err(), "{bad:?} was accepted");
        }
        assert_eq!(
            load(&[("PORT", "x")]).unwrap_err().to_string(),
            r#"PORT="x": want a whole number from 1 to 65535"#
        );
    }

    #[test]
    fn timeouts_take_their_range_ends() {
        for key in ["READ_TIMEOUT_SECONDS", "WRITE_TIMEOUT_SECONDS"] {
            for good in ["1", "300"] {
                assert!(load(&[(key, good)]).is_ok(), "{key}={good}");
            }
        }
    }

    #[test]
    fn an_empty_setting_is_not_an_unset_one() {
        for key in [
            "HOST",
            "PORT",
            "MAX_NAME_LENGTH",
            "READ_TIMEOUT_SECONDS",
            "WRITE_TIMEOUT_SECONDS",
            "ALLOWED_HOSTS",
        ] {
            let err = load(&[(key, "")]).unwrap_err().to_string();
            assert!(err.starts_with(&format!("{key} is set but empty")), "{key}: {err}");
        }
    }

    #[test]
    fn allowed_hosts_follow_host() {
        for (host, extra) in [
            ("127.0.0.1", None),
            ("10.0.0.5", Some("10.0.0.5")),
            ("0:0::1", None),
            ("fd00::5", Some("fd00::5")),
            ("0.0.0.0", None),
            ("::", None),
        ] {
            let mut want = hosts(&LOOPBACK_HOSTS);
            want.extend(extra.map(str::to_owned));
            assert_eq!(load(&[("HOST", host)]).map(|c| c.allowed_hosts), Ok(want), "{host}");
        }
        assert_eq!(
            load(&[("HOST", "10.0.0.5"), ("ALLOWED_HOSTS", "app.example.invalid")]).map(|c| c.allowed_hosts),
            Ok(hosts(&["app.example.invalid"]))
        );
    }

    #[test]
    fn allowed_hosts_refuses_what_names_no_host() {
        let too_many = "a,".repeat(16) + "a";
        let too_long = "a.".repeat(127) + "a";
        for bad in [
            "*",
            "0.0.0.0",
            "::",
            "localhost:8080",
            "[::1]",
            "fe80::1%eth0",
            "a,,b",
            "app.example.invalid.",
            "-x.example.invalid",
            "http://localhost",
            too_many.as_str(),
            too_long.as_str(),
        ] {
            let err = load(&[("ALLOWED_HOSTS", bad)]).unwrap_err().to_string();
            assert!(err.starts_with("ALLOWED_HOSTS"), "{bad:?}: {err}");
        }
        let sixteen = "a,".repeat(15) + "a";
        assert_eq!(
            load(&[("ALLOWED_HOSTS", &sixteen)]).map(|c| c.allowed_hosts),
            Ok(hosts(&["a"]))
        );
    }
}
