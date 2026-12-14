package app.backend.config;

import org.springframework.boot.context.properties.ConfigurationProperties;
import org.springframework.boot.context.properties.bind.DefaultValue;

/**
 * The backend's own settings, bound from {@code backend.*} properties or {@code BACKEND_*}
 * environment variables. Every limit has a default and a range: it can be changed, never turned
 * off.
 *
 * @param maxNameLength the longest name {@code /api/hello} accepts, in characters (1 to 1024,
 *     default 64)
 */
@ConfigurationProperties("backend")
public record BackendProperties(@DefaultValue("64") int maxNameLength) {

  /** The highest {@link #maxNameLength} allowed. */
  public static final int MAX_NAME_LENGTH_LIMIT = 1024;

  /** Refuses values outside their range. */
  public BackendProperties {
    if (maxNameLength < 1 || maxNameLength > MAX_NAME_LENGTH_LIMIT) {
      throw new IllegalArgumentException(
          "backend.max-name-length=" + maxNameLength + ": want 1 to " + MAX_NAME_LENGTH_LIMIT);
    }
  }
}
