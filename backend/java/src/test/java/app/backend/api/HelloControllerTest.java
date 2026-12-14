package app.backend.api;

import static org.assertj.core.api.Assertions.assertThat;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.core.env.Environment;

/** The API through the real server on a random port, with the name limit set to 5. */
@SpringBootTest(
    webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
    properties = "backend.max-name-length=5")
class HelloControllerTest {

  private static HttpClient client;

  @Autowired private Environment environment;

  @BeforeAll
  static void startClient() {
    client = HttpClient.newHttpClient();
  }

  @AfterAll
  static void stopClient() {
    client.close();
  }

  private HttpResponse<String> get(String path) throws IOException, InterruptedException {
    String port = environment.getRequiredProperty("local.server.port");
    URI uri = URI.create("http://localhost:" + port + path);
    return client.send(HttpRequest.newBuilder(uri).build(), HttpResponse.BodyHandlers.ofString());
  }

  @Test
  void health() throws Exception {
    HttpResponse<String> res = get("/health");
    assertThat(res.statusCode()).isEqualTo(200);
    assertThat(res.headers().firstValue("content-type")).hasValue("application/json");
    assertThat(res.body()).isEqualTo("{\"status\":\"ok\"}");
  }

  @Test
  void hello() throws Exception {
    assertThat(get("/api/hello").body()).isEqualTo("{\"message\":\"Hello, world!\"}");
    assertThat(get("/api/hello?name=Ada").body()).isEqualTo("{\"message\":\"Hello, Ada!\"}");
  }

  @Test
  void badNamesAreRefused() throws Exception {
    for (String path : new String[] {"/api/hello?name=toolong", "/api/hello?name=a%00b"}) {
      HttpResponse<String> res = get(path);
      assertThat(res.statusCode()).as(path).isEqualTo(400);
      assertThat(res.body())
          .isEqualTo(
              "{\"error\":\"name must be 1 to the configured number of printable characters\"}");
    }
  }
}
