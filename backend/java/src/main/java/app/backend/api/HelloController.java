package app.backend.api;

import app.backend.config.BackendProperties;
import java.util.Map;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

/** {@code GET /health} and {@code GET /api/hello?name=X}, both answering JSON. */
@RestController
public class HelloController {

  private final int maxNameLength;

  /**
   * Makes the controller.
   *
   * @param properties the backend's settings
   */
  public HelloController(BackendProperties properties) {
    this.maxNameLength = properties.maxNameLength();
  }

  /**
   * Says the server is up.
   *
   * @return {@code {"status":"ok"}}
   */
  @GetMapping("/health")
  public Map<String, String> health() {
    return Map.of("status", "ok");
  }

  /**
   * Greets a name.
   *
   * @param name the name; "world" when it is missing or empty
   * @return {@code {"message":"Hello, <name>!"}}
   */
  @GetMapping("/api/hello")
  public Map<String, String> hello(@RequestParam(defaultValue = "") String name) {
    return Map.of("message", Greeting.of(name, maxNameLength));
  }

  /**
   * Answers a bad name with 400.
   *
   * @param e the refusal
   * @return {@code {"error":"..."}}
   */
  @ExceptionHandler(Greeting.BadNameException.class)
  @ResponseStatus(HttpStatus.BAD_REQUEST)
  public Map<String, String> badName(Greeting.BadNameException e) {
    return Map.of("error", e.getMessage());
  }
}
