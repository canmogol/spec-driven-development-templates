//! The backend's settings, and the one place that reads the environment. Every limit has a default and a range: it
//! can be changed, never turned off.

use std::fmt;
use std::net::{IpAddr, Ipv4Addr};

/// The server's settings.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Config {
    /// Address to listen on, from `HOST`: an IP address, default 127.0.0.1 so only this machine reaches the sample (it
    /// has no authentication); a container sets 0.0.0.0.
    pub host: IpAddr,
    /// Port to listen on, from `PORT` (default 8080).
    pub port: u16,
    /// Longest name `/api/hello` accepts, in characters, from `MAX_NAME_LENGTH` (default 64).
    pub max_name_length: usize,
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
    /// A value that is not a whole number in its range.
    pub fn from_env() -> Result<Self, BadSetting> {
        // The one owner of environment reads (clippy.toml).
        #[allow(clippy::disallowed_methods)]
        Self::load(|key| std::env::var(key).ok())
    }

    /// Reads the settings through `get`, so tests can pass their own values.
    ///
    /// # Errors
    /// A value that is not a whole number in its range.
    pub fn load(get: impl Fn(&str) -> Option<String>) -> Result<Self, BadSetting> {
        let port = whole(&get, "PORT", 8080, 1, 65_535)?;
        Ok(Self {
            host: address(&get, "HOST", IpAddr::V4(Ipv4Addr::LOCALHOST))?,
            port: u16::try_from(port).map_err(|_| BadSetting(format!("PORT={port}: out of range")))?,
            max_name_length: whole(&get, "MAX_NAME_LENGTH", 64, 1, 1024)?,
        })
    }
}

fn address(get: &impl Fn(&str) -> Option<String>, key: &str, fallback: IpAddr) -> Result<IpAddr, BadSetting> {
    match get(key).filter(|raw| !raw.is_empty()) {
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
    match get(key).filter(|raw| !raw.is_empty()) {
        None => Ok(fallback),
        Some(raw) => raw
            .parse::<usize>()
            .ok()
            .filter(|n| (lowest..=highest).contains(n))
            .ok_or_else(|| BadSetting(format!("{key}={raw:?}: want a whole number from {lowest} to {highest}"))),
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use std::collections::HashMap;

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
                max_name_length: 64
            })
        );
    }

    #[test]
    fn values_from_the_environment() {
        assert_eq!(
            load(&[("HOST", "0.0.0.0"), ("PORT", "9000"), ("MAX_NAME_LENGTH", "5")]),
            Ok(Config {
                host: IpAddr::V4(Ipv4Addr::UNSPECIFIED),
                port: 9000,
                max_name_length: 5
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
        ] {
            assert!(load(&[bad]).is_err(), "{bad:?} was accepted");
        }
        assert_eq!(
            load(&[("PORT", "x")]).unwrap_err().to_string(),
            r#"PORT="x": want a whole number from 1 to 65535"#
        );
    }
}
