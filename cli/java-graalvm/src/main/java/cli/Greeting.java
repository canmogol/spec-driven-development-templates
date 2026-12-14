package cli;

/** The hello command's text, plain or as JSON. */
final class Greeting {
  private Greeting() {}

  /** The text the hello command prints for {@code name}. */
  static String of(String name) {
    return "Hello, " + name + "!";
  }

  /** The greeting as one line: the text, or with {@code json} an object {"greeting": text}. */
  static String render(String greeting, boolean json) {
    return json ? "{\"greeting\":" + jsonString(greeting) + "}" : greeting;
  }

  /** {@code text} as a JSON string, quotes included. */
  static String jsonString(String text) {
    StringBuilder out = new StringBuilder().append('"');
    for (int i = 0; i < text.length(); i++) {
      char c = text.charAt(i);
      switch (c) {
        case '"' -> out.append("\\\"");
        case '\\' -> out.append("\\\\");
        case '\n' -> out.append("\\n");
        case '\r' -> out.append("\\r");
        case '\t' -> out.append("\\t");
        default -> {
          if (c < 0x20) {
            out.append(String.format(java.util.Locale.ROOT, "\\u%04x", (int) c));
          } else {
            out.append(c);
          }
        }
      }
    }
    return out.append('"').toString();
  }
}
