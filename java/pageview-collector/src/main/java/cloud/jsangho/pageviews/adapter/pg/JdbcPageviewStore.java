package cloud.jsangho.pageviews.adapter.pg;

import cloud.jsangho.pageviews.app.port.PageviewStore;
import java.sql.Connection;
import java.sql.Date;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;

/**
 * {@code wrestlers}·{@code wiki_pageviews} JDBC 어댑터. 표와 제약 이름은 alembic이 만든 것을 그대로
 * 쓴다(스키마 정본은 백엔드 {@code wiki_pageview_orm}).
 *
 * <p>연결 하나를 자동 커밋 없이 열고, 유스케이스가 끝에 commit/rollback 한다.
 */
public final class JdbcPageviewStore implements PageviewStore, AutoCloseable {

    private static final String UPSERT = """
            INSERT INTO wiki_pageviews (wrestler_name, article_title, day, views)
            VALUES (?, ?, ?, ?)
            ON CONFLICT ON CONSTRAINT uq_wiki_pageviews_article_day DO UPDATE
            SET views = EXCLUDED.views,
                wrestler_name = EXCLUDED.wrestler_name,
                collected_at = now()
            """;

    private final Connection connection;

    public JdbcPageviewStore(Connection connection) throws SQLException {
        this.connection = connection;
        this.connection.setAutoCommit(false);
    }

    @Override
    public List<String> wrestlerNames() {
        try (PreparedStatement st = connection.prepareStatement("SELECT name FROM wrestlers ORDER BY name");
             ResultSet rs = st.executeQuery()) {
            List<String> names = new ArrayList<>();
            while (rs.next()) {
                String name = rs.getString(1);
                if (name != null && !name.isEmpty()) {
                    names.add(name);
                }
            }
            return names;
        } catch (SQLException e) {
            throw new IllegalStateException("명부를 읽지 못했습니다", e);
        }
    }

    @Override
    public Optional<LocalDate> latestDay(String article) {
        try (PreparedStatement st = connection.prepareStatement(
                "SELECT max(day) FROM wiki_pageviews WHERE article_title = ?")) {
            st.setString(1, article);
            try (ResultSet rs = st.executeQuery()) {
                rs.next();
                Date day = rs.getDate(1);
                return Optional.ofNullable(day).map(Date::toLocalDate);
            }
        } catch (SQLException e) {
            throw new IllegalStateException("마지막 수집일을 읽지 못했습니다: " + article, e);
        }
    }

    @Override
    public int upsert(String wrestlerName, String article, Map<LocalDate, Integer> views) {
        if (views.isEmpty()) {
            return 0;
        }
        try (PreparedStatement st = connection.prepareStatement(UPSERT)) {
            for (Map.Entry<LocalDate, Integer> e : new TreeMap<>(views).entrySet()) {
                st.setString(1, wrestlerName);
                st.setString(2, article);
                st.setDate(3, Date.valueOf(e.getKey()));
                st.setInt(4, e.getValue());
                st.addBatch();
            }
            st.executeBatch();
            return views.size();
        } catch (SQLException e) {
            throw new IllegalStateException("조회수를 쓰지 못했습니다: " + article, e);
        }
    }

    @Override
    public void commit() {
        try {
            connection.commit();
        } catch (SQLException e) {
            throw new IllegalStateException("커밋 실패", e);
        }
    }

    @Override
    public void rollback() {
        try {
            connection.rollback();
        } catch (SQLException e) {
            throw new IllegalStateException("롤백 실패", e);
        }
    }

    @Override
    public void close() throws SQLException {
        connection.close();
    }
}
