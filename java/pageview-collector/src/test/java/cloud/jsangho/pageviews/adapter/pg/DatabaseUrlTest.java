package cloud.jsangho.pageviews.adapter.pg;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertThrows;

import org.junit.jupiter.api.Test;

class DatabaseUrlTest {

    @Test
    void SQLAlchemy_URL을_JDBC로_바꾸고_비밀번호_인코딩을_푼다() {
        DatabaseUrl db = DatabaseUrl.parse(
                "postgresql+psycopg://postgres.abc:p%40ss%2Bw0rd@aws-0-ap-northeast-2.pooler.supabase.com:5432/postgres?sslmode=require");
        assertEquals("jdbc:postgresql://aws-0-ap-northeast-2.pooler.supabase.com:5432/postgres", db.jdbcUrl());
        assertEquals("postgres.abc", db.user());
        assertEquals("p@ss+w0rd", db.password());
    }

    @Test
    void toString에_비밀번호가_없다() {
        DatabaseUrl db = DatabaseUrl.parse("postgresql://u:secret@h:5432/d");
        assertFalse(db.toString().contains("secret"));
    }

    @Test
    void 빈_값이나_다른_스킴은_거부한다() {
        assertThrows(IllegalArgumentException.class, () -> DatabaseUrl.parse(""));
        assertThrows(IllegalArgumentException.class, () -> DatabaseUrl.parse("mysql://u:p@h/d"));
    }
}
