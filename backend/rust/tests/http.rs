//! The API through its router, and once through a real socket.

use axum::body::Body;
use axum::http::{Request, StatusCode};
use http_body_util::BodyExt;
use serde_json::{Value, json};
use tokio::io::{AsyncReadExt, AsyncWriteExt};
use tower::ServiceExt;

async fn get(path: &str) -> (StatusCode, Value) {
    let res = backend::app(5)
        .oneshot(Request::get(path).body(Body::empty()).unwrap())
        .await
        .unwrap();
    let status = res.status();
    assert_eq!(res.headers()["content-type"], "application/json");
    let bytes = res.into_body().collect().await.unwrap().to_bytes();
    (status, serde_json::from_slice(&bytes).unwrap())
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
async fn a_real_server_answers() {
    let listener = tokio::net::TcpListener::bind("127.0.0.1:0").await.unwrap();
    let addr = listener.local_addr().unwrap();
    tokio::spawn(async move { axum::serve(listener, backend::app(64)).await.unwrap() });
    // Tests own their connections; the rule is for the server's code (clippy.toml).
    #[allow(clippy::disallowed_methods)]
    let mut stream = tokio::net::TcpStream::connect(addr).await.unwrap();
    stream
        .write_all(b"GET /health HTTP/1.1\r\nHost: test\r\nConnection: close\r\n\r\n")
        .await
        .unwrap();
    let mut reply = String::new();
    stream.read_to_string(&mut reply).await.unwrap();
    // The reply came over the network: no assert message prints it (CodeQL's rust/log-injection).
    assert!(reply.starts_with("HTTP/1.1 200 OK\r\n"), "the reply is not a 200 OK");
    assert!(reply.ends_with(r#"{"status":"ok"}"#), "the body is not the ok status");
}
