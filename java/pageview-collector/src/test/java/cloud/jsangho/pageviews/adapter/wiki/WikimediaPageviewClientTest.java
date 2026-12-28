package cloud.jsangho.pageviews.adapter.wiki;

import static org.junit.jupiter.api.Assertions.assertEquals;

import com.fasterxml.jackson.databind.ObjectMapper;
import java.time.LocalDate;
import java.util.Map;
import org.junit.jupiter.api.Test;

class WikimediaPageviewClientTest {

    @Test
    void 타임스탬프_앞_8자를_날로_읽는다() throws Exception {
        String payload = """
                {"items":[
                  {"article":"Iyo_Sky","timestamp":"2026122600","views":1520},
                  {"article":"Iyo_Sky","timestamp":"2026122700","views":4811}
                ]}
                """;
        Map<LocalDate, Integer> views = WikimediaPageviewClient.parse(new ObjectMapper().readTree(payload));
        assertEquals(Map.of(LocalDate.of(2026, 12, 26), 1520, LocalDate.of(2026, 12, 27), 4811), views);
    }

    @Test
    void 항목이_없으면_빈_결과다() throws Exception {
        assertEquals(Map.of(), WikimediaPageviewClient.parse(new ObjectMapper().readTree("{}")));
    }
}
