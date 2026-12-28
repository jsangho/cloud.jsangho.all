package cloud.jsangho.pageviews.app;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertTrue;

import cloud.jsangho.pageviews.app.port.PageviewSource;
import cloud.jsangho.pageviews.app.port.PageviewStore;
import cloud.jsangho.pageviews.domain.WikiTitle;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import org.junit.jupiter.api.Test;

class CollectPageviewsTest {

    private static final LocalDate YESTERDAY = LocalDate.of(2026, 12, 27);

    /** 메모리 저장소 — 커밋된 것과 안 된 것을 나눠 센다. */
    static final class FakeStore implements PageviewStore {
        final Map<String, LocalDate> latest = new HashMap<>();
        final List<String> pending = new ArrayList<>();
        final List<String> committed = new ArrayList<>();
        boolean rolledBack;

        @Override public List<String> wrestlerNames() { return List.of("Asuka", "Ghost"); }
        @Override public Optional<LocalDate> latestDay(String a) { return Optional.ofNullable(latest.get(a)); }
        @Override public int upsert(String w, String a, Map<LocalDate, Integer> v) {
            v.keySet().forEach(d -> pending.add(a + "@" + d));
            return v.size();
        }
        @Override public void commit() { committed.addAll(pending); pending.clear(); }
        @Override public void rollback() { pending.clear(); rolledBack = true; }
    }

    private static final Map<String, WikiTitle> RESOLVED = Map.of(
            "Asuka (wrestler)", new WikiTitle("Asuka (wrestler)", "Asuka (wrestler)", false),
            "Ghost (wrestler)", new WikiTitle("Ghost (wrestler)", null, false),
            "Ghost", new WikiTitle("Ghost", null, false));

    /** 요청된 기간의 하루하루에 10회를 돌려준다. */
    private static final class RangeSource implements PageviewSource {
        final List<String> calls = new ArrayList<>();
        @Override public Optional<Map<LocalDate, Integer>> daily(String a, LocalDate s, LocalDate e) {
            calls.add(a + " " + s + ".." + e);
            Map<LocalDate, Integer> m = new HashMap<>();
            for (LocalDate d = s; !d.isAfter(e); d = d.plusDays(1)) m.put(d, 10);
            return Optional.of(m);
        }
    }

    @Test
    void 처음이면_days일치를_받아_커밋한다() {
        FakeStore store = new FakeStore();
        RangeSource source = new RangeSource();
        var report = new CollectPageviews(store, t -> Optional.of(RESOLVED), source, () -> {})
                .run(YESTERDAY, 3, true);
        assertEquals(List.of("Asuka (wrestler) 2026-12-25..2026-12-27"), source.calls);
        assertEquals(3, store.committed.size());
        assertEquals(3, report.written());
        assertEquals("문서 없음", report.choice().orElseThrow().skipped().get("Ghost"));
        assertEquals(30, report.weekly().get(0).views());
    }

    @Test
    void 마지막_날_다음_날부터_이어받고_이미_어제까지_있으면_건너뛴다() {
        FakeStore store = new FakeStore();
        store.latest.put("Asuka (wrestler)", YESTERDAY.minusDays(2));
        RangeSource source = new RangeSource();
        new CollectPageviews(store, t -> Optional.of(RESOLVED), source, () -> {}).run(YESTERDAY, 90, true);
        assertEquals(List.of("Asuka (wrestler) 2026-12-26..2026-12-27"), source.calls);

        store.latest.put("Asuka (wrestler)", YESTERDAY);
        source.calls.clear();
        var report = new CollectPageviews(store, t -> Optional.of(RESOLVED), source, () -> {})
                .run(YESTERDAY, 90, true);
        assertTrue(source.calls.isEmpty());
        assertEquals(0, report.written());
    }

    @Test
    void 드라이런은_세기만_하고_되돌린다() {
        FakeStore store = new FakeStore();
        var report = new CollectPageviews(store, t -> Optional.of(RESOLVED), new RangeSource(), () -> {})
                .run(YESTERDAY, 5, false);
        assertEquals(5, report.written());
        assertTrue(store.committed.isEmpty());
        assertTrue(store.rolledBack);
    }

    @Test
    void 제목_해석이_실패하면_아무것도_받지_않는다() {
        FakeStore store = new FakeStore();
        RangeSource source = new RangeSource();
        var report = new CollectPageviews(store, t -> Optional.empty(), source, () -> {}).run(YESTERDAY, 5, true);
        assertTrue(report.choice().isEmpty());
        assertTrue(source.calls.isEmpty());
    }

    @Test
    void 문서_하나가_실패해도_나머지는_진행하고_실패로_센다() {
        FakeStore store = new FakeStore();
        var report = new CollectPageviews(store, t -> Optional.of(RESOLVED), (a, s, e) -> Optional.empty(), () -> {})
                .run(YESTERDAY, 5, true);
        assertEquals(List.of("Asuka"), report.failed());
        assertEquals(0, report.written());
    }
}
