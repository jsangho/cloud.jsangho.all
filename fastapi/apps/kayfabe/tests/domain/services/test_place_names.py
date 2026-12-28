from kayfabe.domain.services.place_names import PLACE_NAMES_KO
from kayfabe.domain.services.riser_reasons import mentions


def test_places_in_real_headlines_are_found() -> None:
    """2026-12-28에 잘못 옮겨진 제목들 — 표가 그 지명을 잡아야 한다."""
    title = "Paige On Winning AEW Women's World Title: 'Having That Moment At Wembley'"
    found = {en for en in PLACE_NAMES_KO if mentions(en, title)}
    assert found == {"Wembley"}
    assert PLACE_NAMES_KO["Wembley"] == "웸블리"
    msg = "Rey Mysterio Wrestles Final Match At Madison Square Garden"
    assert {en for en in PLACE_NAMES_KO if mentions(en, msg)} == {
        "Madison Square Garden"
    }


def test_every_entry_has_korean() -> None:
    assert all(en.strip() and ko.strip() for en, ko in PLACE_NAMES_KO.items())
