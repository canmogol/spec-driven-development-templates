//! The HTTP API: `GET /health` and `GET /api/hello?name=X`, both answering JSON. A request whose `Host` isn't
//! allowed gets 421 before anything else.

pub mod config;
pub mod server;

use std::collections::HashSet;
use std::net::{Ipv4Addr, Ipv6Addr};
use std::sync::Arc;

use axum::extract::{Query, Request, State};
use axum::http::{StatusCode, header};
use axum::middleware::{self, Next};
use axum::response::{IntoResponse, Response};
use axum::routing::get;
use axum::{Json, Router};
use serde::Deserialize;
use serde_json::json;

/// A name that is too long or holds characters that don't print.
#[derive(Debug, PartialEq, Eq)]
pub struct BadName;

impl std::fmt::Display for BadName {
    fn fmt(&self, f: &mut std::fmt::Formatter<'_>) -> std::fmt::Result {
        f.write_str("name must be 1 to the configured number of printable characters")
    }
}

/// The greeting for `name` ("world" when it is empty).
///
/// # Errors
/// [`BadName`] for more than `max_length` characters or a control character.
pub fn greeting(name: &str, max_length: usize) -> Result<String, BadName> {
    let who = if name.is_empty() { "world" } else { name };
    if who.chars().count() > max_length || who.chars().any(|c| c.is_control() || is_format(c)) {
        return Err(BadName);
    }
    Ok(format!("Hello, {who}!"))
}

// Bidirectional overrides and other invisible format characters.
fn is_format(c: char) -> bool {
    matches!(c, '\u{200B}'..='\u{200F}' | '\u{202A}'..='\u{202E}' | '\u{2060}'..='\u{2069}' | '\u{FEFF}')
}

#[derive(Deserialize)]
struct HelloQuery {
    #[serde(default)]
    name: String,
}

async fn health() -> Json<serde_json::Value> {
    Json(json!({ "status": "ok" }))
}

async fn hello(State(max_length): State<usize>, Query(query): Query<HelloQuery>) -> Response {
    match greeting(&query.name, max_length) {
        Ok(message) => Json(json!({ "message": message })).into_response(),
        Err(e) => (StatusCode::BAD_REQUEST, Json(json!({ "error": e.to_string() }))).into_response(),
    }
}

/// A `Host` header's name or address without the port, in the form `ALLOWED_HOSTS` keeps (lower case, an IP address
/// as Rust prints it), or `None` when it isn't one: a bad port, an IPv6 address with a zone or without brackets.
#[must_use]
pub fn host_name(header: &str) -> Option<String> {
    let (host, port) = if let Some(rest) = header.strip_prefix('[') {
        let (inside, port) = rest.split_once(']')?;
        (inside.parse::<Ipv6Addr>().ok()?.to_string(), port)
    } else {
        let (host, port) = header.find(':').map_or((header, ""), |i| header.split_at(i));
        if host.is_empty() {
            return None;
        }
        let host = host
            .parse::<Ipv4Addr>()
            .map_or_else(|_| host.to_ascii_lowercase(), |ip| ip.to_string());
        (host, port)
    };
    let digits = port.strip_prefix(':').unwrap_or(port);
    (port.is_empty() || (port.starts_with(':') && digits.bytes().all(|b| b.is_ascii_digit()))).then_some(host)
}

/// Answers 421 to a request whose `Host` isn't allowed, on every path and method. Against DNS rebinding: a hostile
/// page whose own name resolves to this machine is same-origin to the browser, so CORS can't stop it, but its
/// requests carry its name, which isn't on the list.
async fn check_host(allowed: Arc<HashSet<String>>, req: Request, next: Next) -> Response {
    let host = req
        .headers()
        .get(header::HOST)
        .and_then(|h| h.to_str().ok())
        .and_then(host_name);
    let authority = req.uri().authority().map(|a| host_name(a.as_str()));
    let ok = |h: &Option<String>| h.as_ref().is_some_and(|h| allowed.contains(h));
    if !ok(&host) || authority.is_some_and(|a| !ok(&a)) {
        let error = "This server doesn't answer for that host name; see ALLOWED_HOSTS.";
        return (StatusCode::MISDIRECTED_REQUEST, Json(json!({ "error": error }))).into_response();
    }
    next.run(req).await
}

/// The API's router: names up to `max_name_length` characters, requests whose `Host` names one of `allowed_hosts`
/// (`config::Config::allowed_hosts`).
pub fn app(max_name_length: usize, allowed_hosts: &[String]) -> Router {
    let allowed: Arc<HashSet<String>> = Arc::new(allowed_hosts.iter().cloned().collect());
    Router::new()
        .route("/health", get(health))
        .route("/api/hello", get(hello))
        .with_state(max_name_length)
        .layer(middleware::from_fn(move |req: Request, next: Next| {
            check_host(Arc::clone(&allowed), req, next)
        }))
}

#[cfg(test)]
mod tests {
    use super::*;
    use proptest::prelude::*;

    #[test]
    fn greets_up_to_the_limit() {
        assert_eq!(greeting("", 5), Ok("Hello, world!".to_owned()));
        assert_eq!(greeting("ééééé", 5), Ok("Hello, ééééé!".to_owned()));
        assert_eq!(greeting("éééééé", 5), Err(BadName));
        assert_eq!(greeting("a\u{0}b", 5), Err(BadName));
        assert_eq!(greeting("\u{202E}x", 5), Err(BadName));
    }

    proptest! {
        // proptest prints the failing input and keeps it in proptest-regressions/ to replay first next time.
        #[test]
        fn greets_or_refuses_any_string(name in "\\PC{0,80}|.{0,80}") {
            match greeting(&name, 64) {
                Ok(got) => prop_assert!(got.starts_with("Hello, ") && got.ends_with('!')),
                Err(e) => prop_assert_eq!(e, BadName),
            }
        }
    }
}
