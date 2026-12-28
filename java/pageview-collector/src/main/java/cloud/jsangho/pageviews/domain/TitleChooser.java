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

    private TitleChooser() {}

    /** 해석기에 물어볼 문자열 — 접미사 붙은 이름 전부, 그다음 이름 그대로 전부. */
    public static List<String> queries(List<String> names) {
        List<String> wanted = clean(names);
        List<String> out = new ArrayList<>();
        wanted.forEach(n -> out.add(n + SUFFIX));
        out.addAll(wanted);
        return out;
    }

    public static TitleChoice choose(List<String> names, Map<String, WikiTitle> resolved) {
        Map<String, String> picked = new LinkedHashMap<>();
        Map<String, String> skipped = new LinkedHashMap<>();
        for (String name : clean(names)) {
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
