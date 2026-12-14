package cli;

import java.io.FileDescriptor;
import java.io.FileOutputStream;
import java.io.OutputStreamWriter;
import java.io.PrintWriter;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.Callable;
import picocli.CommandLine;
import picocli.CommandLine.Command;
import picocli.CommandLine.Model.CommandSpec;
import picocli.CommandLine.ParameterException;
import picocli.CommandLine.Spec;

/** The program: connects the commands to the process (arguments, standard streams, exit code). */
@Command(
    name = Main.NAME,
    mixinStandardHelpOptions = true,
    versionProvider = Version.class,
    description = "The project's command-line program",
    subcommands = {HelloCommand.class})
public final class Main implements Callable<Integer> {
  /** The program's name for the help and version: pom.xml's cli.name (MainTest checks). */
  static final String NAME = "{{CLI_NAME}}";

  @Spec CommandSpec spec;

  /** The only place the process exits (ArchitectureTest checks that). */
  public static void main(String[] args) {
    PrintWriter out = writer(FileDescriptor.out);
    PrintWriter err = writer(FileDescriptor.err);
    int code = run(args, out, err);
    err.flush();
    System.exit(code);
  }

  /** Runs the program with {@code args} and returns its exit code; see {@link ExitCodes}. */
  static int run(String[] args, PrintWriter out, PrintWriter err) {
    CommandLine commandLine = new CommandLine(new Main()).setOut(out).setErr(err);
    int code = commandLine.execute(args);
    boolean writeFailed = out.checkError(); // flushes, then says whether any write failed
    if (code == ExitCodes.OK && writeFailed) {
      err.println(NAME + ": writing the output failed");
      return ExitCodes.FAILURE;
    }
    return code;
  }

  @Override
  public Integer call() {
    throw new ParameterException(spec.commandLine(), "no command given");
  }

  private static PrintWriter writer(FileDescriptor fd) {
    return new PrintWriter(
        new OutputStreamWriter(new FileOutputStream(fd), StandardCharsets.UTF_8), false);
  }
}
