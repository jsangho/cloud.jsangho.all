package cloud.jsangho.pageviews;

import cloud.jsangho.pageviews.adapter.pg.DatabaseUrl;
import cloud.jsangho.pageviews.adapter.pg.JdbcPageviewStore;
import cloud.jsangho.pageviews.adapter.wiki.MediaWikiTitleResolver;
import cloud.jsangho.pageviews.adapter.wiki.WikimediaPageviewClient;
import cloud.jsangho.pageviews.app.CollectPageviews;
import cloud.jsangho.pageviews.app.CollectPageviews.Report;
import cloud.jsangho.pageviews.domain.TitleChoice;
import java.sql.DriverManager;
import java.time.LocalDate;
import java.time.ZoneOffset;
import java.util.Map;
import java.util.TreeMap;

/**
 * 선수 위키 조회수 수집기 — 진입점이자 조립 지점.
 *
 * <pre>java -jar pageview-collector.jar [--days 90] [--apply]</pre>
 *
 * 기본은 드라이런이다. 접속 주소는 환경변수 {@code DATABASE_URL}(백엔드와 같은 값).
 */
public final class Main {

    static final int EXIT_USAGE = 2;
    static final int EXIT_NO_DATABASE = 4;
    static final int EXIT_TITLES_FAILED = 5;
    static final int DEFAULT_DAYS = 90;

    /** Wikimedia REST는 넉넉하지만 한꺼번에 몰지 않는다. */
    private static final long PAUSE_MILLIS = 200;

    private Main() {}

    /** 인자 해석 결과. 잘못된 인자면 {@code null}. */
    record Args(boolean apply, int days) {
        static Args parse(String[] argv) {
            boolean apply = false;
            int days = DEFAULT_DAYS;
            for (int i = 0; i < argv.length; i++) {
                switch (argv[i]) {
                    case "--apply" -> apply = true;
                    case "--days" -> {
                        if (i + 1 >= argv.length || !argv[i + 1].matches("\\d+")) {
                            return null;
                        }
                        days = Integer.parseInt(argv[++i]);
                    }
                    default -> {
                        return null;
                    }
                }
            }
            return days > 0 ? new Args(apply, days) : null;
        }
    }

    public static void main(String[] argv) throws Exception {
        Args args = Args.parse(argv);
        if (args == null) {
            System.out.println("사용법: pageview-collector [--days 90] [--apply]");
            System.exit(EXIT_USAGE);
        }
        String raw = System.getenv("DATABASE_URL");
        if (raw == null || raw.isBlank()) {
            System.out.println("DATABASE_URL이 비어 있습니다 — 더미 모드에서는 돌릴 수 없습니다.");
            System.exit(EXIT_NO_DATABASE);
        }
        DatabaseUrl db = DatabaseUrl.parse(raw);
        LocalDate yesterday = LocalDate.now(ZoneOffset.UTC).minusDays(1);

        Report report;
        try (JdbcPageviewStore store = new JdbcPageviewStore(
                DriverManager.getConnection(db.jdbcUrl(), db.user(), db.password()))) {
            CollectPageviews useCase = new CollectPageviews(
                    store, new MediaWikiTitleResolver(), new WikimediaPageviewClient(), Main::pause);
            report = useCase.run(yesterday, args.days(), args.apply());
        }
        System.exit(print(report, yesterday, args.apply()));
    }

    private static int print(Report report, LocalDate yesterday, boolean apply) {
        if (report.choice().isEmpty()) {
            System.out.println("위키 제목 해석에 실패했습니다 — 아무것도 받지 않았습니다.");
            return EXIT_TITLES_FAILED;
        }
        TitleChoice choice = report.choice().get();
        System.out.printf("선수 %d명 · 문서 고름 %d · 건너뜀 %d%n",
                report.wrestlers(), choice.chosen().size(), choice.skipped().size());
        for (Map.Entry<String, String> e : new TreeMap<>(choice.skipped()).entrySet()) {
            System.out.printf("  건너뜀  %-28s %s%n", e.getKey(), e.getValue());
        }
        report.failed().forEach(n -> System.out.printf("  실패    %s%n", n));
        System.out.printf("%n최근 7일 조회수 상위 10 (어제 %s 기준):%n", yesterday);
        report.weekly().stream().limit(10)
                .forEach(w -> System.out.printf("  %-28s %,8d%n", w.wrestler(), w.views()));
        System.out.printf("%n%s: %d행 · 실패 %d개 문서%n",
                apply ? "반영 완료" : "드라이런 — 쓸 예정", report.written(), report.failed().size());
        if (!apply) {
            System.out.println("아무것도 쓰지 않았습니다. 쓰려면 --apply");
        }
        return 0;
    }

    private static void pause() {
        try {
            Thread.sleep(PAUSE_MILLIS);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }
}
