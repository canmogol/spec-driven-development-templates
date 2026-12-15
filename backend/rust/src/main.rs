//! Runs the backend until it gets Ctrl-C or SIGTERM.

use std::net::SocketAddr;

use backend::config::Config;
use backend::server::Limits;
use serde_json::json;
use tokio::signal::unix::{SignalKind, signal};

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let config = Config::from_env()?;
    let addr = SocketAddr::from((config.host, config.port));
    let listener = tokio::net::TcpListener::bind(addr).await?;
    let listening = json!({ "level": "info", "msg": "listening", "addr": addr.to_string(),
        "allowedHosts": config.allowed_hosts });
    println!("{listening}");
    let mut term = signal(SignalKind::terminate())?;
    let limits = Limits {
        read: config.read_timeout,
        write: config.write_timeout,
    };
    let app = backend::app(config.max_name_length, &config.allowed_hosts);
    backend::server::serve(listener, app, limits, async move {
        tokio::select! {
            _ = tokio::signal::ctrl_c() => {}
            _ = term.recv() => {}
        }
    })
    .await?;
    Ok(())
}
