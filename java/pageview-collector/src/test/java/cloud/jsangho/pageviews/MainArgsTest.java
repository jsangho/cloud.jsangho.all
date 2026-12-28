package cloud.jsangho.pageviews;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNull;

import org.junit.jupiter.api.Test;

class MainArgsTest {

    @Test
    void 기본은_드라이런_90일() {
        assertEquals(new Main.Args(false, 90), Main.Args.parse(new String[] {}));
    }

    @Test
    void apply와_days를_읽는다() {
        assertEquals(new Main.Args(true, 7), Main.Args.parse(new String[] {"--days", "7", "--apply"}));
    }

    @Test
    void 모르는_인자나_0일은_거부한다() {
        assertNull(Main.Args.parse(new String[] {"--force"}));
        assertNull(Main.Args.parse(new String[] {"--days", "0"}));
        assertNull(Main.Args.parse(new String[] {"--days"}));
    }
}
