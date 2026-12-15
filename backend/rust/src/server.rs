//! The HTTP server with every limit applied: a request's headers, handling a request, and a write the client doesn't
//! take are each bounded. `axum::serve` has no timeouts, so this runs hyper itself, as `axum::serve` does.

use std::convert::Infallible;
use std::future::Future;
use std::io;
use std::pin::Pin;
use std::task::{Context, Poll};
use std::time::Duration;

use axum::Router;
use axum::body::Body;
use hyper::body::Incoming;
use hyper::server::conn::http1;
use hyper_util::rt::{TokioIo, TokioTimer};
use hyper_util::server::graceful::GracefulShutdown;
use tokio::io::{AsyncRead, AsyncWrite, ReadBuf};
use tokio::net::TcpListener;
use tokio::time::{Instant, Sleep};
use tower::ServiceExt;

/// The server's limits.
#[derive(Debug, Clone, Copy, PartialEq, Eq)]
pub struct Limits {
    /// A request's headers must arrive within this, counted from when the connection waits for them, so an idle
    /// kept-alive connection is closed after it too (hyper's header read timeout).
    pub read: Duration,
    /// Handling a request must end within this, or the connection is closed with no answer; a write the client
    /// takes nothing of for this long fails and closes the connection too.
    pub write: Duration,
}

/// How long a stop waits for the requests in progress.
const SHUTDOWN_GRACE: Duration = Duration::from_secs(10);

/// How long to wait after a failed accept (out of file descriptors, say) before the next.
const ACCEPT_BACKOFF: Duration = Duration::from_secs(1);

/// Serves `app` on `listener` with `limits` until `shutdown` completes, then waits up to 10 seconds for the
/// requests in progress.
///
/// # Errors
/// None today; the result leaves room for listener errors that should stop the server.
pub async fn serve(
    listener: TcpListener,
    app: Router,
    limits: Limits,
    shutdown: impl Future<Output = ()>,
) -> io::Result<()> {
    let graceful = GracefulShutdown::new();
    let mut builder = http1::Builder::new();
    builder.timer(TokioTimer::new()).header_read_timeout(limits.read);
    tokio::pin!(shutdown);
    loop {
        let accepted = tokio::select! {
            accepted = listener.accept() => accepted,
            () = &mut shutdown => break,
        };
        let Ok((stream, _)) = accepted else {
            tokio::time::sleep(ACCEPT_BACKOFF).await;
            continue;
        };
        let app = app.clone();
        let service = hyper::service::service_fn(move |req: hyper::Request<Incoming>| {
            let answer = app.clone().oneshot(req.map(Body::new));
            async move {
                // Past the write timeout hyper gets an error, and closes the connection with no answer.
                let answer = tokio::time::timeout(limits.write, answer).await?;
                Ok::<_, tokio::time::error::Elapsed>(answer.unwrap_or_else(|e: Infallible| match e {}))
            }
        });
        let io = TokioIo::new(WriteDeadline::new(stream, limits.write));
        let conn = graceful.watch(builder.serve_connection(io, service));
        tokio::spawn(async move {
            // A connection that ends in an error (a timeout, a reset) has nobody left to tell.
            let _ = conn.await;
        });
    }
    drop(listener);
    let _ = tokio::time::timeout(SHUTDOWN_GRACE, graceful.shutdown()).await;
    Ok(())
}

/// A connection whose writes fail once the client has taken nothing for `limit`: a client that stops reading its
/// answer can't hold the connection for ever.
pub struct WriteDeadline<T> {
    inner: T,
    limit: Duration,
    sleep: Pin<Box<Sleep>>,
    armed: bool,
}

impl<T> WriteDeadline<T> {
    /// Wraps `inner`; must be called within a Tokio runtime.
    pub fn new(inner: T, limit: Duration) -> Self {
        Self {
            inner,
            limit,
            sleep: Box::pin(tokio::time::sleep(limit)),
            armed: false,
        }
    }

    /// Runs one write-side poll: ready disarms the timer, pending arms it, and a timer that ran out fails the write.
    fn guard<R>(
        &mut self,
        cx: &mut Context<'_>,
        op: impl FnOnce(Pin<&mut T>, &mut Context<'_>) -> Poll<io::Result<R>>,
    ) -> Poll<io::Result<R>>
    where
        T: Unpin,
    {
        if let Poll::Ready(result) = op(Pin::new(&mut self.inner), cx) {
            self.armed = false;
            return Poll::Ready(result);
        }
        if !self.armed {
            self.sleep.as_mut().reset(Instant::now() + self.limit);
            self.armed = true;
        }
        if self.sleep.as_mut().poll(cx).is_ready() {
            self.armed = false;
            return Poll::Ready(Err(io::Error::new(
                io::ErrorKind::TimedOut,
                "the client took nothing for the write timeout",
            )));
        }
        Poll::Pending
    }
}

impl<T: AsyncRead + Unpin> AsyncRead for WriteDeadline<T> {
    fn poll_read(self: Pin<&mut Self>, cx: &mut Context<'_>, buf: &mut ReadBuf<'_>) -> Poll<io::Result<()>> {
        Pin::new(&mut self.get_mut().inner).poll_read(cx, buf)
    }
}

impl<T: AsyncWrite + Unpin> AsyncWrite for WriteDeadline<T> {
    fn poll_write(self: Pin<&mut Self>, cx: &mut Context<'_>, buf: &[u8]) -> Poll<io::Result<usize>> {
        self.get_mut().guard(cx, |inner, cx| inner.poll_write(cx, buf))
    }

    fn poll_flush(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<io::Result<()>> {
        self.get_mut().guard(cx, AsyncWrite::poll_flush)
    }

    fn poll_shutdown(self: Pin<&mut Self>, cx: &mut Context<'_>) -> Poll<io::Result<()>> {
        self.get_mut().guard(cx, AsyncWrite::poll_shutdown)
    }
}

#[cfg(test)]
mod tests {
    use super::*;
    use tokio::io::AsyncWriteExt;

    #[tokio::test]
    async fn a_write_the_client_does_not_take_fails_after_the_limit() {
        let (near, _far) = tokio::io::duplex(64); // the far end never reads
        let mut conn = WriteDeadline::new(near, Duration::from_millis(200));
        let started = Instant::now();
        let err = conn.write_all(&[0; 1024]).await.unwrap_err();
        assert_eq!(err.kind(), io::ErrorKind::TimedOut);
        assert!(
            started.elapsed() >= Duration::from_millis(150),
            "failed before the limit"
        );
    }

    #[tokio::test]
    async fn writes_the_client_takes_go_through() {
        let (near, mut far) = tokio::io::duplex(64);
        let mut conn = WriteDeadline::new(near, Duration::from_millis(200));
        let reader = tokio::spawn(async move {
            let mut got = Vec::new();
            tokio::io::AsyncReadExt::read_to_end(&mut far, &mut got)
                .await
                .map(|_| got.len())
        });
        for _ in 0..8 {
            conn.write_all(&[1; 1024]).await.unwrap();
            tokio::time::sleep(Duration::from_millis(50)).await;
        }
        conn.shutdown().await.unwrap(); // ends the stream: the reader finishes while conn still lives
        let read = tokio::time::timeout(Duration::from_secs(5), reader).await;
        assert_eq!(
            read.expect("shutdown didn't end the stream").unwrap().unwrap(),
            8 * 1024
        );
        drop(conn);
    }
}
