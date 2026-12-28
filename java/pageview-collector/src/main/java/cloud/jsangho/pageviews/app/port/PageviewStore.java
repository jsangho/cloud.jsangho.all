package cloud.jsangho.pageviews.app.port;

import java.time.LocalDate;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** {@code wrestlers} 명부를 읽고 {@code wiki_pageviews}에 쓴다. */
public interface PageviewStore {

    List<String> wrestlerNames();

    Optional<LocalDate> latestDay(String article);

    /** 같은 (문서, 날)은 덮어쓴다. 쓴 행 수를 돌려준다. */
    int upsert(String wrestlerName, String article, Map<LocalDate, Integer> views);

    void commit();

    void rollback();
}
