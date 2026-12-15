package app.backend.api;

import static org.assertj.core.api.Assertions.assertThat;

import java.io.IOException;
import java.time.Duration;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.core.env.Environment;

/** Tomcat's timeouts, from the backend's settings, through the real server with 1-second limits. */
@SpringBootTest(
    webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
    properties = {"backend.connection-timeout-seconds=1", "backend.idle-timeout-seconds=1"})
class ServerLimitsTest {

  private static final Duration BOUND = Duration.ofSeconds(10);

  @Autowired private Environment environment;

  private int port() {
    return Integer.parseInt(environment.getRequiredProperty("local.server.port"));
  }

  @Test
  void cutsOffAClientThatSendsItsRequestTooSlowly() throws IOException {
    RawHttp.Closed closed =
        RawHttp.exchange(port(), "GET /health HTTP/1.1\r\nHost: 127.0.0.1\r\n", BOUND);
    assertThat(closed.reply()).doesNotContain(" 200 ");
    assertThat(closed.took()).isGreaterThanOrEqualTo(Duration.ofMillis(800));
  }

  @Test
  void closesAKeptAliveConnectionWithNoNextRequest() throws IOException {
    RawHttp.Closed closed =
        RawHttp.exchange(port(), "GET /health HTTP/1.1\r\nHost: 127.0.0.1\r\n\r\n", BOUND);
    assertThat(closed.reply()).startsWith("HTTP/1.1 200 ");
    assertThat(closed.took()).isGreaterThanOrEqualTo(Duration.ofMillis(800));
  }
}
