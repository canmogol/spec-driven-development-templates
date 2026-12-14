package app.backend;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.ConfigurationPropertiesScan;

/** Starts the backend. */
@SpringBootApplication
@ConfigurationPropertiesScan
public class BackendApplication {

  /**
   * Runs the server until it is stopped.
   *
   * @param args Spring Boot arguments, such as {@code --server.port=9000}
   */
  public static void main(String[] args) {
    SpringApplication.run(BackendApplication.class, args);
  }
}
