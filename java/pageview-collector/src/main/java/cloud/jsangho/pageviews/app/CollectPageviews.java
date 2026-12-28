package cloud.jsangho.pageviews.app;

import cloud.jsangho.pageviews.app.port.PageviewSource;
import cloud.jsangho.pageviews.app.port.PageviewStore;
import cloud.jsangho.pageviews.app.port.TitleResolver;
import cloud.jsangho.pageviews.domain.TitleChoice;
import cloud.jsangho.pageviews.domain.TitleChooser;
import cloud.jsangho.pageviews.domain.WikiTitle;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;

/**
 * 선수 위키 문서의 일별 조회수를 모은다.
 *
 * <p>문서마다 마지막으로 받은 날 다음 날부터 <b>어제까지</b> 받는다(오늘 값은 아직 덜 찼다).
 * 처음이면 {@code days}일 전부터. {@code apply}가 거짓이면 끝에 되돌린다(드라이런).
 */
public final class CollectPageviews {

    /** 한 번 돌린 결과. {@code choice}가 비어 있으면 제목 해석이 실패해 아무것도 받지 않았다. */
    public record Report(
            int wrestlers,
            Optional<TitleChoice> choice,
            int written,
            List<String> failed,
            List<WeeklyTotal> weekly) {}

    public record WeeklyTotal(String wrestler, int views) {}

    private final PageviewStore store;
    private final TitleResolver titles;
    private final PageviewSource source;
    private final Runnable pause;

    public CollectPageviews(
            PageviewStore store, TitleResolver titles, PageviewSource source, Runnable pause) {
        this.store = store;
        this.titles = titles;
        this.source = source;
        this.pause = pause;
    }

    public Report run(LocalDate yesterday, int days, boolean apply) {
        List<String> names = store.wrestlerNames();
        Optional<Map<String, WikiTitle>> resolved = titles.resolve(TitleChooser.queries(names));
        if (resolved.isEmpty()) {
            store.rollback();
            return new Report(names.size(), Optional.empty(), 0, List.of(), List.of());
        }
        TitleChoice choice = TitleChooser.choose(names, resolved.get());

        int written = 0;
        List<String> failed = new ArrayList<>();
        List<WeeklyTotal> weekly = new ArrayList<>();
        for (Map.Entry<String, String> e : new TreeMap<>(choice.chosen()).entrySet()) {
            String name = e.getKey();
            String article = e.getValue();
            LocalDate start = store.latestDay(article)
                    .map(d -> d.plusDays(1))
                    .orElse(yesterday.minusDays(days - 1L));
            if (start.isAfter(yesterday)) {
                continue;
            }
            Optional<Map<LocalDate, Integer>> views = source.daily(article, start, yesterday);
            pause.run();
            if (views.isEmpty()) {
                failed.add(name);
                continue;
            }
            LocalDate weekStart = yesterday.minusDays(7);
            int lastWeek = views.get().entrySet().stream()
                    .filter(v -> v.getKey().isAfter(weekStart))
                    .mapToInt(Map.Entry::getValue)
                    .sum();
            weekly.add(new WeeklyTotal(name, lastWeek));
            written += apply ? store.upsert(name, article, views.get()) : views.get().size();
        }
        if (apply) {
            store.commit();
        } else {
            store.rollback();
        }
        weekly.sort((a, b) -> Integer.compare(b.views(), a.views()));
        return new Report(names.size(), Optional.of(choice), written, failed, weekly);
    }
}
