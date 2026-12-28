package cloud.jsangho.pageviews.domain;

import static org.junit.jupiter.api.Assertions.assertEquals;

import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class TitleChooserTest {

    private static WikiTitle doc(String q, String title) {
        return new WikiTitle(q, title, false);
    }

    @Test
    void 접미사_문서가_있으면_그것을_고른다() {
        Map<String, WikiTitle> resolved = Map.of(
                "Penta (wrestler)", doc("Penta (wrestler)", "Penta (wrestler)"),
                "Penta", doc("Penta", "Penta"));
        TitleChoice choice = TitleChooser.choose(List.of("Penta"), resolved);
        assertEquals(Map.of("Penta", "Penta (wrestler)"), choice.chosen());
    }

    @Test
    void 접미사가_없으면_이름_그대로_리다이렉트_목적지를_쓴다() {
        Map<String, WikiTitle> resolved = Map.of(
                "IYO SKY (wrestler)", new WikiTitle("IYO SKY (wrestler)", null, false),
                "IYO SKY", doc("IYO SKY", "Iyo Sky"));
        assertEquals(Map.of("IYO SKY", "Iyo Sky"), TitleChooser.choose(List.of("IYO SKY"), resolved).chosen());
    }

    @Test
    void 동음이의와_없는_문서는_이유와_함께_건너뛴다() {
        Map<String, WikiTitle> resolved = Map.of(
                "Erik", new WikiTitle("Erik", "Erik", true),
                "Nobody", new WikiTitle("Nobody", null, false));
        TitleChoice choice = TitleChooser.choose(List.of("Erik", "Nobody"), resolved);
        assertEquals(Map.of(), choice.chosen());
        assertEquals(Map.of("Erik", "동음이의 문서", "Nobody", "문서 없음"), choice.skipped());
    }

    @Test
    void 두_선수가_같은_문서로_가면_둘_다_뺀다() {
        Map<String, WikiTitle> resolved = Map.of(
                "Angelo Dawkins", doc("Angelo Dawkins", "Street Profits"),
                "Montez Ford", doc("Montez Ford", "Street Profits"),
                "Asuka", doc("Asuka", "Asuka (wrestler)"));
        TitleChoice choice = TitleChooser.choose(List.of("Angelo Dawkins", "Montez Ford", "Asuka"), resolved);
        assertEquals(Map.of("Asuka", "Asuka (wrestler)"), choice.chosen());
        assertEquals("다른 선수와 같은 문서(Street Profits)", choice.skipped().get("Montez Ford"));
    }

    @Test
    void 고정된_이름은_고정_문서만_보고_이름_그대로의_문서를_쓰지_않는다() {
        Map<String, WikiTitle> resolved = Map.of(
                "Angel", doc("Angel", "Angel"),
                "Angel Garza", doc("Angel Garza", "Angel Garza"));
        assertEquals(Map.of("Angel", "Angel Garza"), TitleChooser.choose(List.of("Angel"), resolved).chosen());
        assertEquals(List.of("Angel Garza"), TitleChooser.queries(List.of("Angel")));
    }

    @Test
    void 고정_문서가_없으면_규칙으로_돌아가지_않고_뺀다() {
        Map<String, WikiTitle> resolved = Map.of(
                "Angel", doc("Angel", "Angel"),
                "Angel Garza", new WikiTitle("Angel Garza", null, false));
        TitleChoice choice = TitleChooser.choose(List.of("Angel"), resolved);
        assertEquals(Map.of(), choice.chosen());
        assertEquals("고정 문서 없음(Angel Garza)", choice.skipped().get("Angel"));
    }

    @Test
    void 질의는_접미사_전부_다음_이름_전부이고_공백을_정리한다() {
        assertEquals(List.of("A (wrestler)", "B (wrestler)", "A", "B"),
                TitleChooser.queries(List.of(" A ", "", "B")));
    }
}
