"""역대 PLE 순위표 — 명부 선수의 연도별 전적에서 여러 순위를 낸다(2026-12-30).

데이터 센터의 옛 「승률 순위」는 **이 사이트가 다룬 경기만** 셌다(1인당 0.35경기라
1위가 5승 0패 100%로 찍혔다). 여기는 위키 결과표 역대 통산(`ple_career_results`)을 센다.

**비율 순위에는 바닥을 둔다** — 판정 경기가 적은 사람의 100%를 위에 세우지 않는다.
바닥 숫자는 응답에 실어 화면이 함께 적는다.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass

from kayfabe.domain.services.ple_career_results import YearRecord, career_total

#: 통산 승률에 오르는 최소 판정 경기(승+패).
CAREER_RATE_FLOOR = 20
#: 올해 승률에 오르는 최소 판정 경기.
YEAR_RATE_FLOOR = 4
TOP = 5


@dataclass(frozen=True)
class LeaderRow:
    name: str
    #: 순위를 정한 값 — 승수·경기 수·해 수는 정수, 승률은 0~1.
    value: float
    wins: int
    losses: int
    draws: int


@dataclass(frozen=True)
class Leaderboard:
    key: str
    title: str
    #: 이 순위가 무엇을 세는가 — 화면이 제목 아래 그대로 적는다.
    note: str
    rows: tuple[LeaderRow, ...]


def ple_leaderboards(
    records: Mapping[str, Sequence[YearRecord]], this_year: int
) -> list[Leaderboard]:
    """선수 → 연도별 전적. 행이 하나도 없는 순위는 돌려주지 않는다."""
    career = {name: career_total(list(years)) for name, years in records.items()}
    this = {
        name: y for name, years in records.items() for y in years if y.year == this_year
    }
    span = {name: len({y.year for y in years}) for name, years in records.items()}

    boards = [
        _board(
            "career-wins",
            "PLE 통산 최다승",
            "위키 결과표 역대 통산 승수",
            career,
            lambda r: r.wins,
        ),
        _board(
            "career-rate",
            "PLE 통산 승률",
            f"승 / (승+패) · 판정 {CAREER_RATE_FLOOR}경기 이상",
            {n: r for n, r in career.items() if r.wins + r.losses >= CAREER_RATE_FLOOR},
            lambda r: r.win_rate or 0.0,
        ),
        _board(
            "career-matches",
            "PLE 최다 출전",
            "무승부·무효를 포함한 경기 수",
            career,
            lambda r: r.matches,
        ),
        _board(
            "year-wins",
            f"{this_year}년 PLE 최다승",
            f"{this_year}년에 열린 대회만",
            this,
            lambda r: r.wins,
        ),
        _board(
            "year-rate",
            f"{this_year}년 PLE 승률",
            f"승 / (승+패) · 판정 {YEAR_RATE_FLOOR}경기 이상",
            {n: r for n, r in this.items() if r.wins + r.losses >= YEAR_RATE_FLOOR},
            lambda r: r.win_rate or 0.0,
        ),
        _board(
            "seasons",
            "PLE에 선 햇수",
            "한 경기라도 나온 해를 센다",
            career,
            lambda r: 0,
            by_name=span,
        ),
    ]
    return [b for b in boards if b.rows]


def _board(
    key: str,
    title: str,
    note: str,
    pool: Mapping[str, YearRecord],
    metric: Callable[[YearRecord], float],
    *,
    by_name: Mapping[str, int] | None = None,
) -> Leaderboard:
    def value(name: str) -> float:
        return by_name[name] if by_name is not None else metric(pool[name])

    # 같은 값이면 경기 수가 많은 쪽, 그다음 이름 — 매번 같은 순서가 나온다.
    ranked = sorted(
        (n for n in pool if value(n) > 0),
        key=lambda n: (-value(n), -pool[n].matches, n),
    )[:TOP]
    rows = tuple(
        LeaderRow(
            name=n,
            value=value(n),
            wins=pool[n].wins,
            losses=pool[n].losses,
            draws=pool[n].draws,
        )
        for n in ranked
    )
    return Leaderboard(key=key, title=title, note=note, rows=rows)
