package cli;

import java.util.concurrent.Callable;
import picocli.CommandLine.Command;
import picocli.CommandLine.Model.CommandSpec;
import picocli.CommandLine.Option;
import picocli.CommandLine.ParameterException;
import picocli.CommandLine.Spec;

/** {@code hello --name NAME [--json]}: prints a greeting. */
@Command(name = "hello", mixinStandardHelpOptions = true, description = "Print a greeting")
final class HelloCommand implements Callable<Integer> {
  @Spec CommandSpec spec;

  @Option(names = "--name", required = true, paramLabel = "NAME", description = "Who to greet")
  String name = "";

  @Option(names = "--json", description = "Print the greeting as JSON")
  boolean json;

  @Override
  public Integer call() {
    if (name.isBlank()) {
      throw new ParameterException(spec.commandLine(), "--name must not be empty");
    }
    spec.commandLine().getOut().println(Greeting.render(Greeting.of(name), json));
    return ExitCodes.OK;
  }
}
