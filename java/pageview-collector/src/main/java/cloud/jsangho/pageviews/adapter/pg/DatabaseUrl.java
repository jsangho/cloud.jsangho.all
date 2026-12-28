package cloud.jsangho.pageviews.adapter.pg;

import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;

/**
 * 백엔드 {@code .env}의 SQLAlchemy URL을 JDBC 접속값으로 바꾼다 — env 파일을 하나로 유지하려고
 * 같은 {@code DATABASE_URL}을 읽는다.
 *
 * <pre>postgresql+psycopg://USER:PW@HOST:5432/DB  →  jdbc:postgresql://HOST:5432/DB</pre>
 *
 * 사용자명·비밀번호는 URL에서 떼어 따로 넘긴다(퍼센트 인코딩을 푼다). 쿼리 문자열은 버린다 —
 * psycopg 전용 인자가 JDBC에서 뜻이 다르다.
 */
public record DatabaseUrl(String jdbcUrl, String user, String password) {

    public static DatabaseUrl parse(String url) {
        if (url == null || url.isBlank()) {
            throw new IllegalArgumentException("DATABASE_URL이 비어 있습니다");
        }
        int scheme = url.indexOf("://");
        if (scheme < 0 || !url.substring(0, scheme).startsWith("postgres")) {
            throw new IllegalArgumentException("postgresql URL이 아닙니다");
        }
        String rest = url.substring(scheme + 3);
        int at = rest.lastIndexOf('@');
        if (at < 0) {
            throw new IllegalArgumentException("URL에 사용자 정보가 없습니다");
        }
        String userInfo = rest.substring(0, at);
        String hostPart = rest.substring(at + 1);
        int query = hostPart.indexOf('?');
        if (query >= 0) {
            hostPart = hostPart.substring(0, query);
        }
        int colon = userInfo.indexOf(':');
        String user = colon < 0 ? userInfo : userInfo.substring(0, colon);
        String password = colon < 0 ? "" : userInfo.substring(colon + 1);
        return new DatabaseUrl("jdbc:postgresql://" + hostPart, decode(user), decode(password));
    }

    private static String decode(String s) {
        return URLDecoder.decode(s.replace("+", "%2B"), StandardCharsets.UTF_8);
    }

    /** 로그에 비밀번호가 나가지 않게 한다. */
    @Override
    public String toString() {
        return "DatabaseUrl[" + jdbcUrl + ", user=" + user + "]";
    }
}
