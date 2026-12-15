package app.backend.config;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;
import org.springframework.boot.context.properties.bind.BindException;
import org.springframework.boot.context.properties.bind.Binder;
import org.springframework.boot.context.properties.source.MapConfigurationPropertySource;

class BackendPropertiesTest {

  private static final List<String> LOOPBACK = List.of("localhost", "127.0.0.1", "0:0:0:0:0:0:0:1");

  private static BackendProperties names(int maxNameLength) {
    return new BackendProperties(maxNameLength, 10, 60, null);
  }

  private static BackendProperties hosts(List<String> allowedHosts) {
    return new BackendProperties(64, 10, 60, allowedHosts);
  }

  /** Binds the properties as Spring does at start, from {@code backend.*} values. */
  private static BackendProperties bind(Map<String, String> values) {
    return new Binder(new MapConfigurationPropertySource(values))
        .bindOrCreate("backend", BackendProperties.class);
  }

  @Test
  void acceptsTheRange() {
    assertThat(names(1).maxNameLength()).isEqualTo(1);
    assertThat(names(1024).maxNameLength()).isEqualTo(1024);
    assertThat(new BackendProperties(64, 1, 1, null).connectionTimeoutSeconds()).isEqualTo(1);
    assertThat(new BackendProperties(64, 300, 3600, null).idleTimeoutSeconds()).isEqualTo(3600);
  }

  @Test
  void limitsCannotBeTurnedOff() {
    for (int bad : new int[] {0, -1, 1025}) {
      assertThatThrownBy(() -> names(bad))
          .isInstanceOf(IllegalArgumentException.class)
          .hasMessage("backend.max-name-length=" + bad + ": want 1 to 1024");
    }
    for (int bad : new int[] {0, 301}) {
      assertThatThrownBy(() -> new BackendProperties(64, bad, 60, null))
          .hasMessage("backend.connection-timeout-seconds=" + bad + ": want 1 to 300");
    }
    for (int bad : new int[] {0, 3601}) {
      assertThatThrownBy(() -> new BackendProperties(64, 10, bad, null))
          .hasMessage("backend.idle-timeout-seconds=" + bad + ": want 1 to 3600");
    }
  }

  @Test
  void hasDefaultsWhenBoundFromNothing() {
    assertThat(bind(Map.of())).isEqualTo(new BackendProperties(64, 10, 60, null));
  }

  @Test
  void allowedHostsFollowTheServerAddress() {
    BackendProperties unset = names(64);
    assertThat(unset.allowedHostsFor("127.0.0.1")).isEqualTo(LOOPBACK);
    assertThat(unset.allowedHostsFor("0:0::1")).isEqualTo(LOOPBACK);
    assertThat(unset.allowedHostsFor("0.0.0.0")).isEqualTo(LOOPBACK);
    assertThat(unset.allowedHostsFor("::")).isEqualTo(LOOPBACK);
    assertThat(unset.allowedHostsFor("10.0.0.5"))
        .containsExactly("localhost", "127.0.0.1", "0:0:0:0:0:0:0:1", "10.0.0.5");
    assertThat(unset.allowedHostsFor("fd00::5"))
        .containsExactly("localhost", "127.0.0.1", "0:0:0:0:0:0:0:1", "fd00:0:0:0:0:0:0:5");
    assertThat(hosts(List.of("app.example.invalid")).allowedHostsFor("10.0.0.5"))
        .containsExactly("app.example.invalid");
  }

  @Test
  void readsAllowedHostsAsSpringBindsThem() {
    assertThat(
            bind(Map.of("backend.allowed-hosts", " App.Example.invalid ,10.0.0.5")).allowedHosts())
        .containsExactly("app.example.invalid", "10.0.0.5");
    assertThatThrownBy(() -> bind(Map.of("backend.allowed-hosts", "")))
        .isInstanceOf(BindException.class)
        .rootCause()
        .hasMessageStartingWith("backend.allowed-hosts is set but empty");
  }

  @Test
  void allowedHostsRefusesWhatNamesNoHost() {
    for (String bad :
        new String[] {
          "*",
          "0.0.0.0",
          "::",
          "localhost:8080",
          "[::1]",
          "fe80::1%eth0",
          "",
          "app.example.invalid.",
          "-x.example.invalid",
          "http://localhost",
          "a.".repeat(127) + "a"
        }) {
      assertThatThrownBy(() -> hosts(List.of(bad)))
          .as(bad)
          .isInstanceOf(IllegalArgumentException.class)
          .hasMessageStartingWith("backend.allowed-hosts");
    }
    assertThatThrownBy(() -> hosts(List.of()))
        .hasMessageStartingWith("backend.allowed-hosts is set but empty");
    assertThatThrownBy(() -> hosts(java.util.Collections.nCopies(17, "a")))
        .hasMessage("backend.allowed-hosts: 17 hosts; want at most 16");
    assertThat(hosts(java.util.Collections.nCopies(16, "a")).allowedHosts()).containsExactly("a");
  }

  @Test
  void readsTheNameFromAHostHeader() {
    assertThat(HostNames.fromHeader(null)).isEmpty();
    assertThat(HostNames.fromHeader("")).isEmpty();
    assertThat(HostNames.fromHeader("[::1]:x")).isEmpty();
    assertThat(HostNames.fromHeader("[::1")).isEmpty();
    assertThat(HostNames.fromHeader("::1")).isEmpty();
    assertThat(HostNames.fromHeader("a:b:c")).isEmpty();
    assertThat(HostNames.fromHeader("[fe80::1%lo]")).isEmpty();
    assertThat(HostNames.fromHeader("[::ffff:127.0.0.1]")).isEmpty();
    assertThat(HostNames.fromHeader("Example.Invalid:443")).isEqualTo("example.invalid");
    assertThat(HostNames.fromHeader("127.0.0.1:")).isEqualTo("127.0.0.1");
    assertThat(HostNames.fromHeader("[0:0::1]:8080")).isEqualTo("0:0:0:0:0:0:0:1");
  }
}
