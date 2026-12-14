package cli;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;

import com.tngtech.archunit.core.importer.ImportOption;
import com.tngtech.archunit.junit.AnalyzeClasses;
import com.tngtech.archunit.junit.ArchTest;
import com.tngtech.archunit.lang.ArchRule;

/**
 * The commands get their effects only through what {@code Main.run} gives them: only {@code
 * Main.main} exits the process, nothing starts processes, and only {@code cli.apiclient} opens
 * connections. Changing that is a design change, and this test makes it a visible one.
 */
@AnalyzeClasses(packages = "cli", importOptions = ImportOption.DoNotIncludeTests.class)
class ArchitectureTest {
  @ArchTest
  static final ArchRule onlyMainExits =
      noClasses()
          .that()
          .doNotHaveFullyQualifiedName("cli.Main")
          .should()
          .callMethod(System.class, "exit", int.class)
          .because("Main.main is the one place the process exits");

  @ArchTest
  static final ArchRule noProcesses =
      noClasses()
          .should()
          .dependOnClassesThat()
          .haveFullyQualifiedName(ProcessBuilder.class.getName())
          .orShould()
          .dependOnClassesThat()
          .haveFullyQualifiedName(Runtime.class.getName())
          .because("the CLI starts no processes");

  @ArchTest
  static final ArchRule networkOnlyInTheApiClient =
      noClasses()
          .that()
          .resideOutsideOfPackage("cli.apiclient..")
          .should()
          .dependOnClassesThat()
          .resideInAnyPackage("java.net..", "java.net.http..", "javax.net..")
          .because("only cli.apiclient, the client for the project's API, opens connections");
}
