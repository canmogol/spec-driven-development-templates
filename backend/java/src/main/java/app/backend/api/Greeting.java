package app.backend.api;

/** The greeting rule, without HTTP. */
public final class Greeting {

  private Greeting() {}

  /**
   * The greeting for a name, "world" when it is empty.
   *
   * @param name the name, as given
   * @param maxLength the most characters (code points) allowed
   * @return {@code Hello, <name>!}
   * @throws BadNameException for a name that is too long or holds characters that don't print
   */
  public static String of(String name, int maxLength) {
    String who = name.isEmpty() ? "world" : name;
    if (who.codePointCount(0, who.length()) > maxLength || !printable(who)) {
      throw new BadNameException();
    }
    return "Hello, " + who + "!";
  }

  private static boolean printable(String s) {
    return s.codePoints()
        .allMatch(c -> {
          int type = Character.getType(c);
          return type != Character.CONTROL
              && type != Character.FORMAT
              && type != Character.SURROGATE
              && type != Character.PRIVATE_USE
              && type != Character.UNASSIGNED;
        });
  }

  /** A name that is too long or holds characters that don't print. */
  public static final class BadNameException extends IllegalArgumentException {
    private static final long serialVersionUID = 1L;

    BadNameException() {
      super("name must be 1 to the configured number of printable characters");
    }
  }
}
