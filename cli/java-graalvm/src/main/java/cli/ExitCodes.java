package cli;

/** Exit codes, as README.md lists them. */
final class ExitCodes {
  /** Done. */
  static final int OK = 0;

  /** The command ran and failed, for example writing its output. */
  static final int FAILURE = 1;

  /**
   * Bad usage: no command, an unknown command or option, a missing or empty {@code --name}, extra
   * arguments. Picocli gives this code to every {@code ParameterException}.
   */
  static final int USAGE = 2;

  private ExitCodes() {}
}
