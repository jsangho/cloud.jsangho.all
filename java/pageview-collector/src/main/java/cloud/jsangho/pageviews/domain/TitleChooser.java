package cloud.jsangho.pageviews.domain;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Set;
import java.util.stream.Collectors;

/**
 * 선수 이름 → 그 선수의 위키 문서. Python {@code wrestler_wiki_titles.choose_titles}와 같은 규칙이다.
 *
 * <p><b>{@code 이름 (wrestler)}를 먼저 본다.</b> 위키는 같은 이름의 다른 문서가 있을 때 정확히 이
 * 접미사를 붙인다. 거꾸로 하면 {@code Kyoki}·{@code Penta} 같은 이름이 동명의 다른 문서로 간다.
 *
 * <p>동음이의 문서·없는 문서는 고르지 않는다. 두 선수가 같은 문서로 가면 둘 다 뺀다 — 어느 쪽의
 * 조회수인지 알 수 없다.
 */
public final class TitleChooser {

    public static final String SUFFIX = " (wrestler)";

    /**
     * 규칙이 엉뚱한 문서를 집는 이름 → 그 선수의 문서. Python {@code _PINNED}와 같은 표다.
     *
     * <p>{@code 이름 (wrestler)}가 없고 이름 그대로의 문서가 <b>동음이의가 아닌 다른 주제</b>면 규칙이
     * 못 거른다 — {@code Angel}은 종교의 천사 문서라 2026-12-28까지 천사 조회수를 셌다. 여기 고정된
     * 이름은 이 문서만 물어보고, 없으면 고르지 않는다(규칙으로 되돌아가지 않는다).
     */
    public static final Map<String, String> PINNED =
            Map.of(
                    "Angel", "Angel Garza",
                    "Montez Ford", "Montez Ford",
                    "Angelo Dawkins", "Angelo Dawkins",
                    "NARAKU", "Evil (wrestler)");

    private TitleChooser() {}

    /** 해석기에 물어볼 문자열 — 접미사 붙은 이름 전부, 그다음 이름 그대로 전부. */
    public static List<String> queries(List<String> names) {
        List<String> wanted = clean(names);
        List<String> out = new ArrayList<>();
        wanted.stream().filter(n -> !PINNED.containsKey(n)).forEach(n -> out.add(n + SUFFIX));
        wanted.forEach(n -> out.add(PINNED.getOrDefault(n, n)));
        return out;
    }

    public static TitleChoice choose(List<String> names, Map<String, WikiTitle> resolved) {
        Map<String, String> picked = new LinkedHashMap<>();
        Map<String, String> skipped = new LinkedHashMap<>();
        for (String name : clean(names)) {
            if (PINNED.containsKey(name)) {
                WikiTitle pinned = resolved.get(PINNED.get(name));
                if (pinned != null && pinned.usable()) {
                    picked.put(name, pinned.canonical());
                } else {
                    skipped.put(name, "고정 문서 없음(" + PINNED.get(name) + ")");
                }
                continue;
            }
            WikiTitle suffixed = resolved.get(name + SUFFIX);
            WikiTitle plain = resolved.get(name);
            if (suffixed != null && suffixed.usable()) {
                picked.put(name, suffixed.canonical());
            } else if (plain != null && plain.usable()) {
                picked.put(name, plain.canonical());
            } else if (plain != null && plain.disambiguation()) {
                skipped.put(name, "동음이의 문서");
            } else {
                skipped.put(name, "문서 없음");
            }
        }
        Map<String, Long> counts = picked.values().stream()
                .collect(Collectors.groupingBy(t -> t, HashMap::new, Collectors.counting()));
        Set<String> shared = counts.entrySet().stream()
                .filter(e -> e.getValue() > 1)
                .map(Map.Entry::getKey)
                .collect(Collectors.toSet());
        for (String name : List.copyOf(picked.keySet())) {
            String title = picked.get(name);
            if (shared.contains(title)) {
                picked.remove(name);
                skipped.put(name, "다른 선수와 같은 문서(" + title + ")");
            }
        }
        return new TitleChoice(picked, skipped);
    }

    private static List<String> clean(List<String> names) {
        return names.stream()
                .filter(n -> n != null && !n.isBlank())
                .map(String::strip)
                .toList();
    }
}
