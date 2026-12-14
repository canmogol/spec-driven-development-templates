//! The HTTP API: `GET /health` and `GET /api/hello?name=X`, both answering JSON.

pub mod config;

use axum::extract::{Query, State};
use axum::http::StatusCode;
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

/// The API's router.
pub fn app(max_name_length: usize) -> Router {
    Router::new()
        .route("/health", get(health))
        .route("/api/hello", get(hello))
        .with_state(max_name_length)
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
