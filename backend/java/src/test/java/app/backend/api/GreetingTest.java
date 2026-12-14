package app.backend.api;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.Random;
import org.junit.jupiter.api.Test;

class GreetingTest {

  @Test
  void greetsTheWorldOrTheName() {
    assertThat(Greeting.of("", 5)).isEqualTo("Hello, world!");
    assertThat(Greeting.of("Ada", 5)).isEqualTo("Hello, Ada!");
  }

  @Test
  void countsCharactersNotBytes() {
    assertThat(Greeting.of("ééééé", 5)).isEqualTo("Hello, ééééé!");
    assertThat(Greeting.of("😀😀😀😀😀", 5)).isEqualTo("Hello, 😀😀😀😀😀!");
    assertThatThrownBy(() -> Greeting.of("éééééé", 5))
        .isInstanceOf(Greeting.BadNameException.class);
  }

  @Test
  void refusesCharactersThatDoNotPrint() {
    // Built from code points: a direction override or a lone surrogate written literally would be
    // hidden in editors.
    String[] names = {
      "a" + Character.toString(0) + "b",
      Character.toString(0x202E) + "x",
      String.valueOf((char) 0xD800),
      Character.toString(0xE000)
    };
    for (String name : names) {
      assertThatThrownBy(() -> Greeting.of(name, 64))
          .as(name)
          .isInstanceOf(Greeting.BadNameException.class)
          .hasMessage("name must be 1 to the configured number of printable characters");
    }
  }

  /**
   * Property test on seeded random strings; the seed is in the failure message, so a failure can be
   * replayed.
   */
  @Test
  void greetsOrRefusesAnyString() {
    long seed = Long.getLong("property.seed", System.nanoTime());
    Random random = new Random(seed);
    for (int i = 0; i < 2_000; i++) {
      int length = random.nextInt(80);
      StringBuilder name = new StringBuilder();
      for (int j = 0; j < length; j++) {
        name.appendCodePoint(
            random.nextInt(random.nextBoolean() ? 0x80 : Character.MAX_CODE_POINT + 1));
      }
      String input = name.toString();
      boolean plainAscii = input.chars().allMatch(c -> c >= 0x20 && c < 0x7F);
      boolean hasControl = input.chars().anyMatch(c -> c < 0x20);
      try {
        String got = Greeting.of(input, 64);
        assertThat(got)
            .as("seed %d", seed)
            .isEqualTo("Hello, " + (input.isEmpty() ? "world" : input) + "!");
        assertThat(hasControl).as("seed %d: a control character was greeted", seed).isFalse();
      } catch (Greeting.BadNameException e) {
        assertThat(plainAscii && length <= 64)
            .as("seed %d: refused plain %s", seed, input)
            .isFalse();
      }
    }
  }
}
