package app.backend;

import static com.tngtech.archunit.lang.syntax.ArchRuleDefinition.noClasses;

import com.tngtech.archunit.core.importer.ImportOption;
import com.tngtech.archunit.junit.AnalyzeClasses;
import com.tngtech.archunit.junit.ArchTest;
import com.tngtech.archunit.lang.ArchRule;

/** Each kind of side effect is reached from one package only. */
@AnalyzeClasses(packages = "app.backend", importOptions = ImportOption.DoNotIncludeTests.class)
class ArchitectureTest {

  @ArchTest
  static final ArchRule ENVIRONMENT_ONLY_IN_CONFIG =
      noClasses()
          .that()
          .resideOutsideOfPackage("app.backend.config..")
          .should()
          .callMethod(System.class, "getenv")
          .orShould()
          .callMethod(System.class, "getenv", String.class)
          .because("settings are bound in app.backend.config")
          .allowEmptyShould(true);

  @ArchTest
  static final ArchRule PROCESSES_ONLY_IN_PROCESS =
      noClasses()
          .that()
          .resideOutsideOfPackage("app.backend.process..")
          .should()
          .dependOnClassesThat()
          .haveFullyQualifiedName(ProcessBuilder.class.getName())
          .orShould()
          .callMethod(Runtime.class, "exec", String.class)
          .because("processes start in one package, with argument lists")
          .allowEmptyShould(true);

  @ArchTest
  static final ArchRule OUTBOUND_ONLY_IN_OUTBOUND =
      noClasses()
          .that()
          .resideOutsideOfPackage("app.backend.outbound..")
          .should()
          .dependOnClassesThat()
          .resideInAnyPackage("java.net.http..", "org.springframework.web.client..")
          .orShould()
          .dependOnClassesThat()
          .haveFullyQualifiedName(java.net.Socket.class.getName())
          .because("outbound connections have one owner")
          .allowEmptyShould(true);

  @ArchTest
  static final ArchRule API_DOES_NOT_REACH_INTO_THE_APPLICATION_CLASS =
      noClasses()
          .that()
          .resideInAPackage("app.backend.api..")
          .should()
          .dependOnClassesThat()
          .haveSimpleName("BackendApplication");
}
