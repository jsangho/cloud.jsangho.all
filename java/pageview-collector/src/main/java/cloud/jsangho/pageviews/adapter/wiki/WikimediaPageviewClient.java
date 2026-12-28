package cloud.jsangho.pageviews.adapter.wiki;

import cloud.jsangho.pageviews.app.port.PageviewSource;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.time.format.DateTimeFormatter;
import java.util.Map;
import java.util.Optional;
import java.util.TreeMap;

/**
 * Wikimedia Pageviews REST — 문서 하나의 일별 <b>사람</b> 조회수({@code user}, 봇 제외).
 *
 * <p>문서 이름은 정규 제목이어야 한다. 리다이렉트 이름으로 물으면 그 리다이렉트 문서 자체의
 * 조회수(하루 0~3회)가 나온다. 그 기간에 데이터가 없으면 404 — 빈 결과다.
 */
public final class WikimediaPageviewClient implements PageviewSource {

    private static final String BASE =
            "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/all-access/user";

    private static final DateTimeFormatter DAY = DateTimeFormatter.BASIC_ISO_DATE;

    private static final ObjectMapper JSON = new ObjectMapper();

    private final HttpClient http;

    public WikimediaPageviewClient(HttpClient http) {
        this.http = http;
    }

    public WikimediaPageviewClient() {
        this(WikiHttp.client());
    }

    @Override
    public Optional<Map<LocalDate, Integer>> daily(String article, LocalDate start, LocalDate end) {
        String path = URLEncoder.encode(article.replace(' ', '_'), StandardCharsets.UTF_8).replace("+", "%20");
        URI uri = URI.create(BASE + "/" + path + "/daily/" + start.format(DAY) + "/" + end.format(DAY));
        HttpRequest request = HttpRequest.newBuilder(uri)
                .timeout(WikiHttp.TIMEOUT)
                .header("User-Agent", WikiHttp.USER_AGENT)
                .GET()
                .build();
        try {
            HttpResponse<String> response = http.send(request, HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() == 404) {
                return Optional.of(Map.of());
            }
            if (response.statusCode() != 200) {
                System.err.printf("[pageviews] 응답 %d article=%s%n", response.statusCode(), article);
                return Optional.empty();
            }
            return Optional.of(parse(JSON.readTree(response.body())));
        } catch (IOException e) {
            System.err.printf("[pageviews] 요청 실패 article=%s %s%n", article, e.getMessage());
            return Optional.empty();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return Optional.empty();
        }
    }

    /** {@code items[].timestamp}(YYYYMMDDHH) 앞 8자가 날이다. 테스트가 직접 부른다. */
    static Map<LocalDate, Integer> parse(JsonNode payload) {
        Map<LocalDate, Integer> found = new TreeMap<>();
        for (JsonNode item : payload.path("items")) {
            LocalDate day = LocalDate.parse(item.get("timestamp").asText().substring(0, 8), DAY);
            found.put(day, item.get("views").asInt());
        }
        return found;
    }
}
