package cloud.jsangho.pageviews.adapter.wiki;

import cloud.jsangho.pageviews.app.port.TitleResolver;
import cloud.jsangho.pageviews.domain.WikiTitle;
import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.io.IOException;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.HashSet;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Optional;
import java.util.Set;

/**
 * MediaWiki {@code action=query}로 이름 50개씩을 한 번에 확인한다.
 *
 * <p>응답 하나에 세 사실이 함께 온다 — {@code normalized}(표기), {@code redirects}(넘어간 목적지),
 * {@code pages}(목적지의 정체: 없음·동음이의). 물어본 이름에서 출발해 앞의 둘을 따라가면 실제
 * 문서에 닿는다.
 */
public final class MediaWikiTitleResolver implements TitleResolver {

    private static final String API = "https://en.wikipedia.org/w/api.php";

    /** 익명 요청의 {@code titles} 상한. 넘기면 나머지가 조용히 잘린다. */
    static final int BATCH_SIZE = 50;

    private static final ObjectMapper JSON = new ObjectMapper();

    private final HttpClient http;

    public MediaWikiTitleResolver(HttpClient http) {
        this.http = http;
    }

    public MediaWikiTitleResolver() {
        this(WikiHttp.client());
    }

    @Override
    public Optional<Map<String, WikiTitle>> resolve(List<String> titles) {
        List<String> wanted = titles.stream().filter(t -> t != null && !t.isBlank()).map(String::strip).toList();
        Map<String, WikiTitle> out = new LinkedHashMap<>();
        for (int i = 0; i < wanted.size(); i += BATCH_SIZE) {
            List<String> batch = wanted.subList(i, Math.min(i + BATCH_SIZE, wanted.size()));
            Optional<JsonNode> payload = query(batch);
            if (payload.isEmpty()) {
                return Optional.empty();
            }
            out.putAll(read(batch, payload.get()));
        }
        return Optional.of(out);
    }

    private Optional<JsonNode> query(List<String> batch) {
        String params = "action=query&format=json&formatversion=2&redirects=1"
                + "&prop=pageprops&ppprop=disambiguation&titles="
                + URLEncoder.encode(String.join("|", batch), StandardCharsets.UTF_8);
        HttpRequest request = HttpRequest.newBuilder(URI.create(API + "?" + params))
                .timeout(WikiHttp.TIMEOUT)
                .header("User-Agent", WikiHttp.USER_AGENT)
                .GET()
                .build();
        try {
            HttpResponse<String> response = http.send(request, HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() != 200) {
                System.err.printf("[pageviews] 제목 조회 실패 status=%d 이름=%d건%n", response.statusCode(), batch.size());
                return Optional.empty();
            }
            return Optional.of(JSON.readTree(response.body()));
        } catch (IOException e) {
            System.err.println("[pageviews] 제목 조회 실패 " + e.getMessage());
            return Optional.empty();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            return Optional.empty();
        }
    }

    /** 응답 하나를 물어본 이름별 결과로 되짚는다. 테스트가 직접 부른다. */
    static Map<String, WikiTitle> read(List<String> requested, JsonNode payload) {
        JsonNode query = payload.path("query");
        Map<String, String> normalized = pairs(query.path("normalized"));
        Map<String, String> redirects = pairs(query.path("redirects"));
        Map<String, JsonNode> pages = new HashMap<>();
        for (JsonNode page : query.path("pages")) {
            if (page.hasNonNull("title")) {
                pages.put(page.get("title").asText(), page);
            }
        }
        Map<String, WikiTitle> table = new LinkedHashMap<>();
        for (String name : requested) {
            JsonNode page = pages.get(follow(name, normalized, redirects));
            if (page == null || page.path("missing").asBoolean(false) || page.path("invalid").asBoolean(false)) {
                table.put(name, new WikiTitle(name, null, false));
                continue;
            }
            boolean disambiguation = page.path("pageprops").has("disambiguation");
            table.put(name, new WikiTitle(name, page.get("title").asText(), disambiguation));
        }
        return table;
    }

    private static Map<String, String> pairs(JsonNode entries) {
        Map<String, String> out = new HashMap<>();
        for (JsonNode e : entries) {
            if (e.hasNonNull("from") && e.hasNonNull("to")) {
                out.put(e.get("from").asText(), e.get("to").asText());
            }
        }
        return out;
    }

    /** 리다이렉트를 끝까지 따라가되 순환하면 멈춘다. */
    private static String follow(String name, Map<String, String> normalized, Map<String, String> redirects) {
        String title = normalized.getOrDefault(name, name);
        Set<String> seen = new HashSet<>(Set.of(title));
        while (redirects.containsKey(title)) {
            title = redirects.get(title);
            if (!seen.add(title)) {
                break;
            }
        }
        return title;
    }
}
