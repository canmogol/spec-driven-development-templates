package app.backend.api;

import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.InetAddress;
import java.net.Socket;
import java.net.SocketTimeoutException;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

/**
 * Raw HTTP/1.1 over a socket, for the tests that need what {@code HttpClient} won't send: any
 * {@code Host} header, a request that never ends, a connection left open.
 */
final class RawHttp {

  private RawHttp() {}

  /** What the server sent before it closed the connection, and how long that took. */
  record Closed(String reply, Duration took) {}

  /**
   * Sends {@code raw} and reads until the server closes the connection.
   *
   * @throws AssertionError when the server keeps it open for {@code bound}
   */
  static Closed exchange(int port, String raw, Duration bound) throws IOException {
    try (Socket socket = new Socket(InetAddress.ofLiteral("127.0.0.1"), port)) {
      socket.setSoTimeout((int) bound.toMillis());
      long started = System.nanoTime();
      socket.getOutputStream().write(raw.getBytes(StandardCharsets.UTF_8));
      ByteArrayOutputStream reply = new ByteArrayOutputStream();
      InputStream in = socket.getInputStream();
      byte[] buffer = new byte[4096];
      try {
        for (int n = in.read(buffer); n >= 0; n = in.read(buffer)) {
          reply.write(buffer, 0, n);
        }
      } catch (SocketTimeoutException e) {
        throw new AssertionError("the server kept the connection open for " + bound, e);
      } catch (IOException e) {
        // A reset counts as closed.
      }
      return new Closed(
          reply.toString(StandardCharsets.UTF_8), Duration.ofNanos(System.nanoTime() - started));
    }
  }

  /** One request with this {@code Host}; the connection closes after the answer. */
  static String request(int port, String method, String path, String host) throws IOException {
    String raw =
        method
            + " "
            + path
            + " HTTP/1.1\r\nHost: "
            + host
            + "\r\nContent-Length: 0\r\nConnection: close\r\n\r\n";
    return exchange(port, raw, Duration.ofSeconds(10)).reply();
  }
}
