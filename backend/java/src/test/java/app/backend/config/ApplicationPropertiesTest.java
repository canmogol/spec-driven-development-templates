package app.backend.config;

import static org.assertj.core.api.Assertions.assertThat;

import java.io.IOException;
import java.io.InputStream;
import java.util.Properties;
import org.junit.jupiter.api.Test;

/** The server settings in application.properties that keep the sample safe by default. */
class ApplicationPropertiesTest {

  private static Properties load() throws IOException {
    Properties properties = new Properties();
    try (InputStream in =
        ApplicationPropertiesTest.class.getResourceAsStream("/application.properties")) {
      assertThat(in).isNotNull();
      properties.load(in);
    }
    return properties;
  }

  @Test
  void listensOnThisMachineOnlyUnlessHostSaysOtherwise() throws IOException {
    assertThat(load().getProperty("server.address")).isEqualTo("${HOST:127.0.0.1}");
  }

  @Test
  void keepsTheRequestLimits() throws IOException {
    Properties properties = load();
    assertThat(properties.getProperty("server.max-http-request-header-size")).isEqualTo("16KB");
    assertThat(properties.getProperty("server.port")).isEqualTo("${PORT:8080}");
  }

  @Test
  void takesTomcatsTimeoutsFromTheRangeCheckedSettings() throws IOException {
    Properties properties = load();
    assertThat(properties.getProperty("server.tomcat.connection-timeout"))
        .isEqualTo("${backend.connection-timeout-seconds}s");
    assertThat(properties.getProperty("server.tomcat.keep-alive-timeout"))
        .isEqualTo("${backend.idle-timeout-seconds}s");
  }
}
