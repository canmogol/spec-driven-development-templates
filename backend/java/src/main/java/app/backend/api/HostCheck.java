package app.backend.api;

import app.backend.config.BackendProperties;
import app.backend.config.HostNames;
import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.Set;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.core.Ordered;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.web.filter.OncePerRequestFilter;

/**
 * Answers 421 to a request whose {@code Host} isn't allowed, on every path and method and before
 * anything else. Against DNS rebinding: a hostile page whose own name resolves to this machine is
 * same-origin to the browser, so CORS can't stop it, but its requests carry its name, which isn't
 * on the list.
 */
@Component
@Order(Ordered.HIGHEST_PRECEDENCE)
public class HostCheck extends OncePerRequestFilter {

  private static final byte[] REFUSED =
      "{\"error\":\"This server doesn't answer for that host name; see backend.allowed-hosts.\"}"
          .getBytes(StandardCharsets.UTF_8);

  private final Set<String> allowed;

  /**
   * Makes the filter.
   *
   * @param properties the backend's settings
   * @param serverAddress the address the server listens on
   */
  public HostCheck(
      BackendProperties properties, @Value("${server.address:127.0.0.1}") String serverAddress) {
    this.allowed = Set.copyOf(properties.allowedHostsFor(serverAddress));
  }

  /**
   * The hosts this filter answers.
   *
   * @return the allowed names and addresses, in canonical form
   */
  public List<String> allowed() {
    return List.copyOf(allowed);
  }

  @Override
  protected void doFilterInternal(
      HttpServletRequest request, HttpServletResponse response, FilterChain chain)
      throws ServletException, IOException {
    if (!allowed.contains(HostNames.fromHeader(request.getHeader("Host")))) {
      response.setStatus(421);
      response.setContentType("application/json");
      response.setContentLength(REFUSED.length);
      response.getOutputStream().write(REFUSED);
      return;
    }
    chain.doFilter(request, response);
  }
}
