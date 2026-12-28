from kayfabe.domain.services.headline_glossary import glossary_for, koreanize_dates


def test_ambiguous_names_carry_english() -> None:
    known = {"Paige": "페이지", "Rhea Ripley": "리아 리플리", "Michin": "미친"}
    g = glossary_for(["Paige Names Rhea Ripley As A Dream Match At Wembley"], known)
    assert g == {
        "Paige": "페이지(Paige)",
        "Rhea Ripley": "리아 리플리",
        "Wembley": "웸블리",
    }


def test_only_mentioned_names() -> None:
    assert glossary_for(["Cody Rhodes wins"], {"Paige": "페이지"}) == {}


def test_us_dates_become_korean() -> None:
    assert (
        koreanize_dates("WWE SmackDown 결과 12/25/26")
        == "WWE SmackDown 결과 2026년 12월 25일"
    )
    assert koreanize_dates("결과 (12/25): 리포트") == "결과 (12월 25일): 리포트"
    assert koreanize_dates("미리보기 (12/25/2026)") == "미리보기 (2026년 12월 25일)"


def test_non_dates_untouched() -> None:
    for text in ("24/7 챔피언십", "50/50 확률", "10/10 만점이 아니다 13/40"):
        assert koreanize_dates(text) == text


def test_enforce_glossary_replaces_leftover_english() -> None:
    from kayfabe.domain.services.headline_glossary import enforce_glossary

    g = {"MSG": "매디슨 스퀘어 가든", "Paige": "페이지(Paige)", "John Cena": "존 시나"}
    assert (
        enforce_glossary("리브 모건, MSG서 반응", g)
        == "리브 모건, 매디슨 스퀘어 가든서 반응"
    )
    assert enforce_glossary("오바 페미·John Cena 출연", g) == "오바 페미·존 시나 출연"
    # 한글 표기에 영어가 든 항목은 건드리지 않는다
    assert enforce_glossary("페이지(Paige), 복귀", g) == "페이지(Paige), 복귀"
    # 다른 낱말 안의 글자는 건드리지 않는다
    assert enforce_glossary("MSGX 이벤트", g) == "MSGX 이벤트"


def test_legends_join_glossary_but_roster_wins() -> None:
    g = glossary_for(["John Cena and Kane return"], {"Kane": "케인 (명부)"})
    assert g == {"John Cena": "존 시나", "Kane": "케인 (명부)"}


def test_acronyms_must_survive() -> None:
    from kayfabe.domain.services.headline_glossary import keeps_acronyms

    src = "POST NEWS: Mustafa Ali in AEW, KAIRI appears"
    assert not keeps_acronyms(src, "POST NEWS: 무스타파 알리, AEK 합류")
    assert keeps_acronyms(src, "POST NEWS: 무스타파 알리, AEW 합류")
    assert not keeps_acronyms("WWE and AEW", "WWE와 WWE")
    # 약칭이 조사에 붙어도 찾는다
    assert keeps_acronyms("Ali in AEW", "알리, AEW서 활동")


def test_rock_only_as_a_name() -> None:
    assert glossary_for(["Jeff Jarrett Questions Rock Appearance"], {}) == {
        "Jeff Jarrett": "제프 재럿",
        "Rock": "더 락",
    }
    assert glossary_for(["Cody hits a Rock Bottom"], {}) == {}
    assert glossary_for(["rock solid year"], {}) == {}


def test_curly_apostrophe_matches_roster() -> None:
    g = glossary_for(
        ["Call up imminent for Tony D’Angelo"], {"Tony D'Angelo": "토니 디안젤로"}
    )
    assert g == {"Tony D'Angelo": "토니 디안젤로"}


def test_enforce_handles_curly_apostrophe() -> None:
    from kayfabe.domain.services.headline_glossary import enforce_glossary

    g = {"Tony D'Angelo": "토니 디안젤로"}
    assert (
        enforce_glossary("Tony D’Angelo, 메인 로스터 호출 임박", g)
        == "토니 디안젤로, 메인 로스터 호출 임박"
    )
