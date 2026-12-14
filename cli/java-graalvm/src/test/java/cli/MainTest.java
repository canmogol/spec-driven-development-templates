package cli;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import java.io.IOException;
import java.io.PrintWriter;
import java.io.StringWriter;
import java.io.Writer;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.Arguments;
import org.junit.jupiter.params.provider.CsvSource;
import org.junit.jupiter.params.provider.MethodSource;

/**
 * The command line as a user sees it, run in-process on the JVM; scripts/smoke.sh runs the same
 * cases against the native binary. {@code ./mvnw test -Dgolden.update=true} rewrites the golden
 * files in testdata/golden/.
 */
class MainTest {
  private record Result(int code, String out, String err) {}

  private static Result run(String... args) {
    StringWriter out = new StringWriter();
    StringWriter err = new StringWriter();
    int code = Main.run(args, new PrintWriter(out), new PrintWriter(err));
    return new Result(code, out.toString(), err.toString());
  }

  @ParameterizedTest
  @CsvSource({"help.txt, --help", "hello-help.txt, hello --help"})
  void helpMatchesTheGoldenFiles(String file, String args) throws IOException {
    Result result = run(args.split(" "));
    Path path = Path.of("testdata", "golden", file);
    if (Boolean.getBoolean("golden.update")) {
      Files.writeString(path, result.out(), StandardCharsets.UTF_8);
    }
    assertEquals(ExitCodes.OK, result.code());
    assertEquals(Files.readString(path, StandardCharsets.UTF_8), result.out());
  }

  @Test
  void versionComesFromThePom() {
    Result result = run("--version");
    assertEquals(ExitCodes.OK, result.code());
    assertTrue(result.out().matches(Main.NAME + " \\d+\\.\\d+\\.\\d+\\R"), result.out());
  }

  @Test
  void theNameIsThePomsCliName() {
    assertEquals(Version.name(), Main.NAME);
  }

  @Test
  void helloGreets() {
    assertEquals(
        new Result(ExitCodes.OK, "Hello, Ada!" + System.lineSeparator(), ""),
        run("hello", "--name", "Ada"));
  }

  @Test
  void helloJson() {
    assertEquals(
        "{\"greeting\":\"Hello, Ada!\"}" + System.lineSeparator(),
        run("hello", "--name", "Ada", "--json").out());
  }

  static Stream<Arguments> usageErrors() {
    return Stream.of(
            new String[] {},
            new String[] {"hello"},
            new String[] {"hello", "--name", ""},
            new String[] {"hello", "--name", "  "},
            new String[] {"hello", "--name", "Ada", "extra"},
            new String[] {"--no-such-flag"},
            new String[] {"no-such-command"})
        .map(args -> Arguments.of((Object) args));
  }

  @ParameterizedTest
  @MethodSource("usageErrors")
  void usageErrorsExitTwoWithAMessageAndTheUsage(String[] args) {
    Result result = run(args);
    String name = String.join(" ", args);
    assertEquals(ExitCodes.USAGE, result.code(), name);
    assertEquals("", result.out(), name);
    assertTrue(result.err().contains("Usage:"), name + ": " + result.err());
  }

  @ParameterizedTest
  @CsvSource({"hello --name Ada", "--help", "--version", "hello --help"})
  void aFailedWriteExitsOne(String args) {
    Writer broken =
        new Writer() {
          @Override
          public void write(char[] buffer, int offset, int length) throws IOException {
            throw new IOException("disk full");
          }

          @Override
          public void flush() throws IOException {
            throw new IOException("disk full");
          }

          @Override
          public void close() {}
        };
    StringWriter err = new StringWriter();
    int code = Main.run(args.split(" "), new PrintWriter(broken), new PrintWriter(err));
    assertEquals(ExitCodes.FAILURE, code, args);
    assertTrue(err.toString().contains("writing the output failed"), err.toString());
  }

  @Test
  void jsonStringsEscapeQuotesBackslashesAndControlCharacters() {
    assertEquals("\"a\\\"b\\\\c\\nd\\u0001é\"", Greeting.jsonString("a\"b\\c\nd\u0001é"));
  }
}
