//! The API through its router, and through a real server: the `Host` check and the server's limits.

use std::time::{Duration, Instant};

use axum::Router;
use axum::body::Body;
use axum::http::{Request, StatusCode};
use axum::routing::get as route_get;
use backend::server::{Limits, serve};
use http_body_util::BodyExt;
use serde_json::{Value, json};
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tokio::net::TcpStream;
use tower::ServiceExt;

fn allowed() -> Vec<String> {
    ["localhost", "127.0.0.1", "::1", "app.example.invalid"]
        .iter()
        .map(|h| (*h).to_owned())
        .collect()
}

async fn send(method: &str, path: &str, host: &str) -> (StatusCode, Value) {
    let res = backend::app(5, &allowed())
        .oneshot(
            Request::builder()
                .method(method)
                .uri(path)
                .header("host", host)
                .body(Body::empty())
                .unwrap(),
        )
        .await
        .unwrap();
    let status = res.status();
    if status != StatusCode::METHOD_NOT_ALLOWED {
        assert_eq!(res.headers()["content-type"], "application/json", "{method} {path}");
    }
    let bytes = res.into_body().collect().await.unwrap().to_bytes();
    (status, serde_json::from_slice(&bytes).unwrap_or(Value::Null))
}

async fn get(path: &str) -> (StatusCode, Value) {
    send("GET", path, "127.0.0.1:8080").await
}

#[tokio::test]
async fn health() {
    assert_eq!(get("/health").await, (StatusCode::OK, json!({ "status": "ok" })));
}

#[tokio::test]
async fn hello() {
    assert_eq!(
        get("/api/hello").await,
        (StatusCode::OK, json!({ "message": "Hello, world!" }))
    );
    assert_eq!(
        get("/api/hello?name=Ada").await,
        (StatusCode::OK, json!({ "message": "Hello, Ada!" }))
    );
}

#[tokio::test]
async fn bad_names_are_refused() {
    for path in ["/api/hello?name=toolong", "/api/hello?name=a%00b"] {
        let (status, body) = get(path).await;
        assert_eq!(status, StatusCode::BAD_REQUEST, "{path}");
        assert_eq!(
            body["error"],
            "name must be 1 to the configured number of printable characters"
        );
    }
}

#[tokio::test]
async fn allowed_hosts_are_answered() {
    for host in [
        "localhost",
        "localhost:8080",
        "LOCALHOST:1",
        "127.0.0.1",
        "[::1]:8080",
        "[::1]",
        "[0:0::1]",
        "app.example.invalid",
        "APP.example.invalid:80",
    ] {
        assert_eq!(send("GET", "/health", host).await.0, StatusCode::OK, "{host}");
    }
}

// Against DNS rebinding: 421 in the error shape on every path and method, before routing.
#[tokio::test]
async fn other_hosts_get_421() {
    for host in [
        "rebind.example.invalid",
        "rebind.example.invalid:8080",
        "localhost.",
        "",
        "127.0.0.2",
        "[::ffff:127.0.0.1]",
        "0.0.0.0",
        "[fe80::1%25lo]",
        "::1",
        "localhost:x",
        "app.example.invalid.",
        "127.0.0.1.nip.io",
        "localhost.rebind.example.invalid",
    ] {
        for (method, path) in [
            ("GET", "/health"),
            ("GET", "/api/hello?name=Ada"),
            ("POST", "/api/hello"),
            ("OPTIONS", "/health"),
            ("GET", "/nothing"),
        ] {
            let (status, body) = send(method, path, host).await;
            assert_eq!(status, StatusCode::MISDIRECTED_REQUEST, "{host:?} {method} {path}");
            assert!(
                body.as_object().is_some_and(|o| o.len() == 1 && o["error"].is_string()),
                "{host:?} {method} {path}: not the error shape"
            );
        }
    }
    let none = backend::app(5, &[])
        .oneshot(
            Request::get("/health")
                .header("host", "127.0.0.1")
                .body(Body::empty())
                .unwrap(),
        )
        .await
        .unwrap();
    assert_eq!(none.status(), StatusCode::MISDIRECTED_REQUEST);
}

#[tokio::test]
async fn an_absolute_url_must_name_an_allowed_host_too() {
    let res = backend::app(5, &allowed())
        .oneshot(
            Request::get("http://rebind.example.invalid/health")
                .header("host", "127.0.0.1")
                .body(Body::empty())
                .unwrap(),
        )
        .await
        .unwrap();
    assert_eq!(res.status(), StatusCode::MISDIRECTED_REQUEST);
}

const LIMITS: Limits = Limits {
    read: Duration::from_millis(300),
    write: Duration::from_millis(300),
};

/// Starts `serve` with `app` and short limits on a loopback port; returns a connection to it.
async fn connect(app: Router) -> TcpStream {
    let listener = tokio::net::TcpListener::bind("127.0.0.1:0").await.unwrap();
    let addr = listener.local_addr().unwrap();
    tokio::spawn(serve(listener, app, LIMITS, std::future::pending()));
    // Tests own their connections; the rule is for the server's code (clippy.toml).
    #[allow(clippy::disallowed_methods)]
    TcpStream::connect(addr).await.unwrap()
}

/// Reads until the server closes the connection; fails unless that happens within 5 seconds.
async fn closed(stream: &mut TcpStream) -> (String, Duration) {
    let started = Instant::now();
    let mut reply = Vec::new();
    let read = tokio::time::timeout(Duration::from_secs(5), stream.read_to_end(&mut reply)).await;
    assert!(read.is_ok(), "the server kept the connection open");
    (String::from_utf8_lossy(&reply).into_owned(), started.elapsed())
}

fn slow_app() -> Router {
    Router::new().route("/", route_get(|| async { "ok" })).route(
        "/slow",
        route_get(|| async {
            tokio::time::sleep(Duration::from_millis(1500)).await; // well past the write timeout
            "ok"
        }),
    )
}

#[tokio::test]
async fn a_real_server_answers() {
    let mut stream = connect(backend::app(64, &allowed())).await;
    stream
        .write_all(b"GET /health HTTP/1.1\r\nHost: localhost\r\nConnection: close\r\n\r\n")
        .await
        .unwrap();
    let (reply, _) = closed(&mut stream).await;
    // The reply came over the network: no assert message prints it (CodeQL's rust/log-injection).
    assert!(reply.starts_with("HTTP/1.1 200 OK\r\n"), "the reply is not a 200 OK");
    assert!(reply.ends_with(r#"{"status":"ok"}"#), "the body is not the ok status");
}

#[tokio::test]
async fn a_slow_request_is_cut_off() {
    let mut stream = connect(slow_app()).await;
    stream
        .write_all(b"GET / HTTP/1.1\r\nHost: 127.0.0.1\r\n")
        .await
        .unwrap(); // never the blank line
    let (reply, took) = closed(&mut stream).await;
    assert!(!reply.contains(" 200 "), "a request with no end was answered");
    assert!(took >= Duration::from_millis(250), "closed before the read timeout");
}

#[tokio::test]
async fn a_slow_answer_is_cut_off() {
    let mut stream = connect(slow_app()).await;
    stream
        .write_all(b"GET /slow HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
        .await
        .unwrap();
    let (reply, took) = closed(&mut stream).await;
    assert!(reply.is_empty(), "the slow answer arrived");
    assert!(
        took < Duration::from_millis(1500),
        "closed only after the answer was ready"
    );
}

#[tokio::test]
async fn an_idle_connection_is_closed() {
    let mut stream = connect(slow_app()).await;
    stream
        .write_all(b"GET / HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n")
        .await
        .unwrap();
    let (reply, took) = closed(&mut stream).await;
    assert!(
        reply.starts_with("HTTP/1.1 200 OK\r\n"),
        "the first request wasn't answered"
    );
    assert!(took >= Duration::from_millis(250), "closed before the read timeout");
}
