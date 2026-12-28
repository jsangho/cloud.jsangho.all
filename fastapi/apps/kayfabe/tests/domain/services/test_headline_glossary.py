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
