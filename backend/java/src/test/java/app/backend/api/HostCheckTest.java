package app.backend.api;

import static org.assertj.core.api.Assertions.assertThat;

import java.io.IOException;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.core.env.Environment;

/** The Host check through the real server: allowed names answered, any other gets 421 first. */
@SpringBootTest(
    webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
    properties = "backend.allowed-hosts=localhost,127.0.0.1,::1,App.Example.invalid")
class HostCheckTest {

  @Autowired private Environment environment;

  private String send(String method, String path, String host) throws IOException {
    int port = Integer.parseInt(environment.getRequiredProperty("local.server.port"));
    return RawHttp.request(port, method, path, host);
  }

  @Test
  void answersTheAllowedNamesWithOrWithoutAPortInAnyCase() throws IOException {
    for (String host :
        new String[] {
          "localhost",
          "localhost:8080",
          "LOCALHOST:1",
          "127.0.0.1",
          "[::1]:8080",
          "[::1]",
          "[0:0::1]",
          "app.example.invalid",
          "APP.example.invalid:80"
        }) {
      assertThat(send("GET", "/health", host)).as(host).startsWith("HTTP/1.1 200 ");
    }
  }

  @Test
  void refusesAnyOtherHostWith421InTheErrorShapeOnEveryPathAndMethod() throws IOException {
    for (String host :
        new String[] {
          "rebind.example.invalid",
          "rebind.example.invalid:8080",
          "localhost.",
          "127.0.0.2",
          "[::ffff:127.0.0.1]",
          "0.0.0.0",
          "app.example.invalid.",
          "127.0.0.1.nip.io",
          "localhost.rebind.example.invalid"
        }) {
      for (String[] request :
          new String[][] {
            {"GET", "/health"},
            {"GET", "/api/hello?name=Ada"},
            {"POST", "/api/hello"},
            {"OPTIONS", "/health"},
            {"GET", "/nothing"}
          }) {
        String reply = send(request[0], request[1], host);
        String where = host + " " + request[0] + " " + request[1];
        assertThat(reply).as(where).startsWith("HTTP/1.1 421 ");
        assertThat(reply).as(where).containsIgnoringCase("\r\nContent-Type: application/json\r\n");
        assertThat(reply)
            .as(where)
            .endsWith(
                "\r\n\r\n{\"error\":\"This server doesn't answer for that host name; see"
                    + " backend.allowed-hosts.\"}");
      }
    }
  }
}
