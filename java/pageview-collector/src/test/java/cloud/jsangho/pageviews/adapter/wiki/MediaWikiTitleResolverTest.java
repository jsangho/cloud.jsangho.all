package cloud.jsangho.pageviews.adapter.wiki;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import cloud.jsangho.pageviews.domain.WikiTitle;
import com.fasterxml.jackson.databind.ObjectMapper;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class MediaWikiTitleResolverTest {

    /** 실제 API 응답 모양(formatversion=2). */
    private static final String PAYLOAD = """
            {"query":{
              "normalized":[{"from":"IYO_SKY","to":"IYO SKY"}],
              "redirects":[{"from":"IYO SKY","to":"Iyo Sky"},{"from":"Loop A","to":"Loop B"},{"from":"Loop B","to":"Loop A"}],
              "pages":[
                {"title":"Iyo Sky","pageid":1},
                {"title":"Erik","pageid":2,"pageprops":{"disambiguation":""}},
                {"title":"Nobody","missing":true},
                {"title":"Loop A","pageid":3}
              ]}}
            """;

    @Test
    void 정규화와_리다이렉트를_따라가_정체를_읽는다() throws Exception {
        Map<String, WikiTitle> t = MediaWikiTitleResolver.read(
                List.of("IYO_SKY", "Erik", "Nobody", "Loop A"), new ObjectMapper().readTree(PAYLOAD));
        assertEquals("Iyo Sky", t.get("IYO_SKY").canonical());
        assertTrue(t.get("IYO_SKY").usable());
        assertTrue(t.get("Erik").disambiguation());
        assertFalse(t.get("Erik").usable());
        assertNull(t.get("Nobody").canonical());
        assertEquals("Loop A", t.get("Loop A").canonical(), "순환 리다이렉트에서 멈춘다");
    }
}
