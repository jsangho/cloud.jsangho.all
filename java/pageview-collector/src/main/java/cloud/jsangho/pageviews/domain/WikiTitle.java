package cloud.jsangho.pageviews.domain;

/**
 * 물어본 이름이 위키에서 닿은 문서.
 *
 * @param requested 물어본 문자열
 * @param canonical 리다이렉트를 따라간 정규 제목 — 문서가 없으면 {@code null}
 * @param disambiguation 동음이의 문서인지
 */
public record WikiTitle(String requested, String canonical, boolean disambiguation) {

    /** 선수 문서로 쓸 수 있는가 — 있고, 동음이의가 아니다. */
    public boolean usable() {
        return canonical != null && !disambiguation;
    }
}
