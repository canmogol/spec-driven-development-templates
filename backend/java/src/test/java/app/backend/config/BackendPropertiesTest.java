package app.backend.config;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import org.junit.jupiter.api.Test;

class BackendPropertiesTest {

  @Test
  void acceptsTheRange() {
    assertThat(new BackendProperties(1).maxNameLength()).isEqualTo(1);
    assertThat(new BackendProperties(1024).maxNameLength()).isEqualTo(1024);
  }

  @Test
  void limitsCannotBeTurnedOff() {
    for (int bad : new int[] {0, -1, 1025}) {
      assertThatThrownBy(() -> new BackendProperties(bad))
          .isInstanceOf(IllegalArgumentException.class)
          .hasMessage("backend.max-name-length=" + bad + ": want 1 to 1024");
    }
  }
}
