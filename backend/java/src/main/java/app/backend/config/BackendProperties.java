package app.backend.config;

import java.util.ArrayList;
import java.util.List;
import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.boot.context.properties.bind.DefaultValue;

/**
 * The backend's own settings, bound from {@code backend.*} properties or {@code BACKEND_*}
 * environment variables. Every limit has a default and a range: it can be changed, never turned
 * off.
 *
 * @param maxNameLength the longest name {@code /api/hello} accepts, in characters (1 to 1024,
 *     default 64)
 * @param connectionTimeoutSeconds how long Tomcat waits on the client, reading the request or
 *     writing the answer, before it closes the connection (1 to 300, default 10)
 * @param idleTimeoutSeconds how long a kept-alive connection waits for its next request (1 to 3600,
 *     default 60)
 * @param allowedHosts the host names and IP addresses a request's {@code Host} may name, without
 *     ports (1 to 16); unset ({@code null}), the loopback names plus {@code server.address}, unless
 *     it is every interface
 */
@ConfigurationProperties("backend")
public record BackendProperties(
    @DefaultValue("64") int maxNameLength,
    @DefaultValue("10") int connectionTimeoutSeconds,
    @DefaultValue("60") int idleTimeoutSeconds,
    List<String> allowedHosts) {

  /** The highest {@link #maxNameLength} allowed. */
  public static final int MAX_NAME_LENGTH_LIMIT = 1024;

  /** The most names {@link #allowedHosts} takes. */
  public static final int MAX_ALLOWED_HOSTS = 16;

  /** The names a client on this machine sends in {@code Host}. */
  public static final List<String> LOOPBACK_HOSTS = List.of("localhost", "127.0.0.1", "::1");

  /** Refuses values outside their range. */
  public BackendProperties {
    range("backend.max-name-length", maxNameLength, MAX_NAME_LENGTH_LIMIT);
    range("backend.connection-timeout-seconds", connectionTimeoutSeconds, 300);
    range("backend.idle-timeout-seconds", idleTimeoutSeconds, 3600);
    if (allowedHosts != null) {
      allowedHosts = canonicalHosts(allowedHosts);
    }
  }

  private static void range(String key, int value, int highest) {
    if (value < 1 || value > highest) {
      throw new IllegalArgumentException(key + "=" + value + ": want 1 to " + highest);
    }
  }

  private static List<String> canonicalHosts(List<String> raw) {
    if (raw.isEmpty()) {
      throw new IllegalArgumentException(
          "backend.allowed-hosts is set but empty: unset it for the default, or give a value");
    }
    if (raw.size() > MAX_ALLOWED_HOSTS) {
      throw new IllegalArgumentException(
          "backend.allowed-hosts: " + raw.size() + " hosts; want at most " + MAX_ALLOWED_HOSTS);
    }
    List<String> hosts = new ArrayList<>();
    for (String entry : raw) {
      String host = HostNames.canonical(entry.strip());
      if (host == null) {
        throw new IllegalArgumentException(
            "backend.allowed-hosts: \""
                + entry
                + "\": want a host name or an IP address, without a port");
      }
      if (HostNames.isEveryAddress(host)) {
        throw new IllegalArgumentException(
            "backend.allowed-hosts: \""
                + entry
                + "\" names every address; list the names clients use");
      }
      if (!hosts.contains(host)) {
        hosts.add(host);
      }
    }
    return List.copyOf(hosts);
  }

  /**
   * The hosts the {@code Host} check allows: {@link #allowedHosts} when set, else the loopback
   * names plus the server's address, unless it is every interface.
   *
   * @param serverAddress {@code server.address}, an IP address
   * @return the allowed names and addresses, in canonical form
   */
  public List<String> allowedHostsFor(String serverAddress) {
    if (allowedHosts != null) {
      return allowedHosts;
    }
    List<String> hosts = new ArrayList<>();
    for (String h : LOOPBACK_HOSTS) {
      hosts.add(HostNames.canonical(h));
    }
    String own = HostNames.canonical(serverAddress);
    if (own != null && !HostNames.isEveryAddress(own) && !hosts.contains(own)) {
      hosts.add(own);
    }
    return List.copyOf(hosts);
  }
}
