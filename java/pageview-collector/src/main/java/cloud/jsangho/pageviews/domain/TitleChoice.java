package cloud.jsangho.pageviews.domain;

import java.util.Map;

/**
 * 선수 이름 → 위키 문서를 고른 결과.
 *
 * @param chosen 선수 이름 → 정규 문서 제목
 * @param skipped 고르지 못한 선수 이름 → 이유
 */
public record TitleChoice(Map<String, String> chosen, Map<String, String> skipped) {

    public TitleChoice {
        chosen = Map.copyOf(chosen);
        skipped = Map.copyOf(skipped);
    }
}
