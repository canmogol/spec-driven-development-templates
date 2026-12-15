package app.backend.config;

import java.net.Inet6Address;
import java.net.InetAddress;
import java.util.Locale;
import java.util.regex.Pattern;

/**
 * Host names and IP addresses in the one form the {@code Host} check compares: host names in lower
 * case, IPv4 addresses in dotted form, IPv6 addresses as {@link InetAddress#getHostAddress()}
 * prints them. Nothing here looks a name up.
 */
public final class HostNames {

  private static final Pattern IPV4 =
      Pattern.compile(
          "(?:(?:25[0-5]|2[0-4]\\d|1\\d\\d|[1-9]?\\d)\\.){3}(?:25[0-5]|2[0-4]\\d|1\\d\\d|[1-9]?\\d)");
  private static final Pattern IPV6_CHARACTERS = Pattern.compile("[0-9A-Fa-f:.]+");
  private static final Pattern HOST_NAME =
      Pattern.compile(
          "[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?(?:\\.[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?)*");
  private static final Pattern PORT = Pattern.compile(":\\d*");

  private HostNames() {}

  /**
   * An IPv6 address in canonical form, or {@code null} when {@code raw} isn't one (an address with
   * a zone, an IPv4-mapped one, anything else).
   */
  static String ipv6(String raw) {
    if (!raw.contains(":") || !IPV6_CHARACTERS.matcher(raw).matches()) {
      return null;
    }
    try {
      return InetAddress.ofLiteral(raw) instanceof Inet6Address a ? a.getHostAddress() : null;
    } catch (IllegalArgumentException e) {
      return null;
    }
  }

  /**
   * A setting's host name or IP address in canonical form, or {@code null} when it is neither.
   *
   * @param raw one entry of {@code backend.allowed-hosts}, or the server's address
   * @return the canonical form, or {@code null}
   */
  static String canonical(String raw) {
    if (IPV4.matcher(raw).matches()) {
      return raw;
    }
    String v6 = ipv6(raw);
    if (v6 != null) {
      return v6;
    }
    return raw.length() <= 253 && HOST_NAME.matcher(raw).matches()
        ? raw.toLowerCase(Locale.ROOT)
        : null;
  }

  /**
   * Whether a canonical address names every interface, as {@code 0.0.0.0} and {@code ::} do.
   *
   * @param canonical a value {@link #canonical} returned
   * @return true for an address for every interface
   */
  static boolean isEveryAddress(String canonical) {
    return canonical.equals("0.0.0.0") || canonical.equals(ipv6("::"));
  }

  /**
   * A {@code Host} header's name or address without the port, in canonical form, or {@code ""} when
   * the header is missing or isn't a host name or address with an optional port.
   *
   * @param header the {@code Host} header, or {@code null}
   * @return the name to look up in the allowed hosts
   */
  public static String fromHeader(String header) {
    if (header == null) {
      return "";
    }
    String host;
    String port;
    if (header.startsWith("[")) {
      int end = header.indexOf(']');
      if (end < 0) {
        return "";
      }
      host = ipv6(header.substring(1, end));
      port = header.substring(end + 1);
    } else {
      int colon = header.indexOf(':');
      host = colon < 0 ? header : header.substring(0, colon);
      port = colon < 0 ? "" : header.substring(colon);
      host = host.contains(":") ? null : host.toLowerCase(Locale.ROOT);
    }
    if (host == null || host.isEmpty() || !(port.isEmpty() || PORT.matcher(port).matches())) {
      return "";
    }
    return host;
  }
}
