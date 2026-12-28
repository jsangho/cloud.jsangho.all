package cloud.jsangho.pageviews.app.port;

import java.time.LocalDate;
import java.util.Map;
import java.util.Optional;

/** 문서 하나의 일별 사람 조회수. */
public interface PageviewSource {

    /** 실패면 비어 있다. 그 기간에 데이터가 없으면 빈 맵이다(실패가 아니다). */
    Optional<Map<LocalDate, Integer>> daily(String article, LocalDate start, LocalDate end);
}
