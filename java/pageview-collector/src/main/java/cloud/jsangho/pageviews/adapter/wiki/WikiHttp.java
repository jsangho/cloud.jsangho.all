package cloud.jsangho.pageviews.adapter.wiki;

import java.net.http.HttpClient;
import java.time.Duration;

/** 위키미디어 요청의 공통값. 다른 위키 어댑터(Python ontology)와 같은 UA를 쓴다. */
final class WikiHttp {

    /** 위키미디어는 연락처 없는 봇 UA를 403으로 막는다 — URL을 함께 보낸다. */
    static final String USER_AGENT = "jsangho-ontology-crawler/1.0 (https://jsangho.cloud)";

    static final Duration TIMEOUT = Duration.ofSeconds(20);

    private WikiHttp() {}

    static HttpClient client() {
        return HttpClient.newBuilder()
                .connectTimeout(TIMEOUT)
                .followRedirects(HttpClient.Redirect.NORMAL)
                .build();
    }
}
