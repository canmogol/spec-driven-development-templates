package cli;

import java.io.IOException;
import java.io.InputStream;
import java.io.UncheckedIOException;
import java.util.Properties;
import picocli.CommandLine.IVersionProvider;

/** The version and the name from the build: pom.xml's, written into version.properties by Maven. */
final class Version implements IVersionProvider {
  /** The version, such as {@code 0.1.0}. */
  static String current() {
    return property("version");
  }

  /** The program's name as pom.xml's {@code cli.name} sets it; {@link Main#NAME} must match it. */
  static String name() {
    return property("name");
  }

  private static String property(String key) {
    try (InputStream in = Version.class.getResourceAsStream("version.properties")) {
      if (in == null) {
        throw new IllegalStateException("version.properties is missing from the build");
      }
      Properties properties = new Properties();
      properties.load(in);
      return properties.getProperty(key);
    } catch (IOException e) {
      throw new UncheckedIOException(e);
    }
  }

  @Override
  public String[] getVersion() {
    return new String[] {Main.NAME + " " + current()};
  }
}
