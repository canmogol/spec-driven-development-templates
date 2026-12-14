//! Runs the backend until it gets Ctrl-C or SIGTERM.

use std::net::{Ipv6Addr, SocketAddr};

use backend::config::Config;
use tokio::signal::unix::{SignalKind, signal};

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let config = Config::from_env()?;
    let listener = tokio::net::TcpListener::bind(SocketAddr::from((Ipv6Addr::UNSPECIFIED, config.port))).await?;
    println!(r#"{{"level":"info","msg":"listening","port":{}}}"#, config.port);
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
