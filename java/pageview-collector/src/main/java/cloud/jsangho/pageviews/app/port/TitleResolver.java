package cloud.jsangho.pageviews.app.port;

import cloud.jsangho.pageviews.domain.WikiTitle;
import java.util.List;
import java.util.Map;
import java.util.Optional;

/** 이름들이 가리키는 위키 문서를 확인한다. */
public interface TitleResolver {

    /** 한 묶음이라도 못 읽으면 비어 있다 — 절반만 확인된 표로 수집을 이어가지 않는다. */
    Optional<Map<String, WikiTitle>> resolve(List<String> titles);
}
