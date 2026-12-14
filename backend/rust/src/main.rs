//! Runs the backend until it gets Ctrl-C or SIGTERM.

use std::net::SocketAddr;

use backend::config::Config;
use tokio::signal::unix::{SignalKind, signal};

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let config = Config::from_env()?;
    let addr = SocketAddr::from((config.host, config.port));
    let listener = tokio::net::TcpListener::bind(addr).await?;
    println!(r#"{{"level":"info","msg":"listening","addr":"{addr}"}}"#);
    let mut term = signal(SignalKind::terminate())?;
    axum::serve(listener, backend::app(config.max_name_length))
        .with_graceful_shutdown(async move {
            tokio::select! {
                _ = tokio::signal::ctrl_c() => {}
                _ = term.recv() => {}
            }
        })
        .await?;
    Ok(())
}
