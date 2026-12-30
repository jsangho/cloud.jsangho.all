"""벨트별 **역대 재위**를 위키 타이틀 이력 문서에서 `title_reigns`로 옮긴다.

- 문서 이름은 `wiki_title_history.BELT_HISTORY_ARTICLES`(사람이 적은 표)에서 온다.
- **보드와 안 맞는 벨트는 쓰지 않는다** — 이력의 마지막 행이 지금 보드의 재위와
  날짜·이름이 둘 다 같아야 한다(`agrees_with_board`). 옛 계보 문서를 잘못 집었거나
  위키 두 문서가 서로 엇갈린 경우(2026-12-28 · ID 여자)를 여기서 거른다.
- 벨트 단위로 통째 다시 쓴다(멱등). 모델을 부르지 않는다.
- 위키에 무리가 가지 않게 문서 사이를 띄운다.

**챔피언 보드 동기화(`sync_champion_board_from_wiki.py`) 뒤에** 돌린다 — 보드가
최신이어야 대조가 맞는다.

    cd fastapi
    PYTHONUTF8=1 PYTHONPATH=apps:. uv run python \\
        apps/kayfabe/scripts/sync_title_reigns_from_wiki.py [--belt "NXT Championship"] [--apply]
"""

from __future__ import annotations

import sys
from pathlib import Path

_APPS_DIR = Path(__file__).resolve().parents[2]
if str(_APPS_DIR) not in sys.path:
    sys.path.insert(0, str(_APPS_DIR))

import asyncio  # noqa: E402

import kayfabe.adapter.inbound.api.v1.ple_events_router  # noqa: F401,E402
from core.matrix.grid_oracle_database_manager import AsyncSessionLocal  # noqa: E402
from kayfabe.adapter.outbound.pg.title_reign_pg_repository import (  # noqa: E402
    TitleReignPgRepository,
)
from kayfabe.app.services.wiki_title_history import (  # noqa: E402
    RETIRED_HISTORY_ARTICLES,
    WikiTitleHistoryLookup,
)
from kayfabe.domain.services.title_reign_parser import agrees_with_board  # noqa: E402
from ontology.dependencies.wiki_article_provider import (  # noqa: E402
    get_wiki_article_port,
)

EXIT_USAGE = 2
EXIT_NO_DATABASE = 4
#: 문서 사이 간격(초). 2026-12-28 조사 중 연속 요청에 429를 받았다.
PAUSE_SECONDS = 1.5


async def main(*, apply: bool, belt: str | None) -> int:
    if AsyncSessionLocal is None:
        print("DATABASE_URL이 비어 있습니다 — 더미 모드에서는 돌릴 수 없습니다.")
        return EXIT_NO_DATABASE

    lookup = WikiTitleHistoryLookup(get_wiki_article_port())
    written = skipped = 0
    async with AsyncSessionLocal() as session:
        repository = TitleReignPgRepository(session)
        belts = [
            b
            for b in await repository.list_board_belts()
            if belt in (None, b.belt_name)
        ]
        print(f"보드 벨트 {len(belts)}개")
        for board in belts:
            history = await lookup.find(board.belt_name)
            await asyncio.sleep(PAUSE_SECONDS)
            if history is None:
                print(f"  {board.belt_name:<42} 문서·표 없음 — 건너뜀")
                skipped += 1
                continue
            last = history.reigns[-1]
            last_text = "공석" if last.is_vacancy else last.champion
            if not agrees_with_board(history.reigns, board.won_on, board.names):
                print(
                    f"  {board.belt_name:<42} ✗ 보드와 다름 — 위키 마지막 {last.won_on} {last_text} "
                    f"/ 보드 {board.won_on} {', '.join(board.names) or '공석'} → 쓰지 않음"
                )
                skipped += 1
                continue
            before = await repository.count_rows(board.belt_name)
            print(
                f"  {board.belt_name:<42} ✓ {len(history.reigns):>3}행 (지금 {before}행) "
                f"· 마지막 {last.won_on} {last_text} · {history.source_title}@{history.source_revision}"
            )
            written += 1
            if apply:
                await repository.replace(history)
        # 폐지된 벨트 — 보드가 없으니 대조 없이 쓴다(`RETIRED_HISTORY_ARTICLES`).
        retired = [b for b in RETIRED_HISTORY_ARTICLES if belt in (None, b)]
        if retired:
            print(f"\n폐지된 벨트 {len(retired)}개")
        for name in retired:
            history = await lookup.find(name)
            await asyncio.sleep(PAUSE_SECONDS)
            if history is None:
                print(f"  {name:<42} 문서·표 없음 — 건너뜀")
                skipped += 1
                continue
            first, last = history.reigns[0], history.reigns[-1]
            before = await repository.count_rows(name)
            print(
                f"  {name:<42} ✓ {len(history.reigns):>3}행 (지금 {before}행) "
                f"· {first.won_on} {first.champion} ~ {last.won_on} {last.champion} "
                f"· {history.source_title}@{history.source_revision}"
            )
            written += 1
            if apply:
                await repository.replace(history)
        if apply:
            await session.commit()
        else:
            await session.rollback()

    verb = "반영 완료" if apply else "드라이런 — 쓸 예정"
    print(f"\n{verb}: {written}개 벨트 · 건너뜀 {skipped}개")
    if not apply:
        print("아무것도 쓰지 않았습니다. 쓰려면 --apply")
    return 0


def _parse(argv: list[str]) -> tuple[bool, str | None] | None:
    apply, belt = False, None
    rest = list(argv)
    while rest:
        arg = rest.pop(0)
        if arg == "--apply":
            apply = True
        elif arg == "--belt" and rest:
            belt = rest.pop(0)
        else:
            return None
    return apply, belt


if __name__ == "__main__":
    parsed = _parse(sys.argv[1:])
    if parsed is None:
        print('사용법: sync_title_reigns_from_wiki.py [--belt "벨트 이름"] [--apply]')
        sys.exit(EXIT_USAGE)
    sys.exit(asyncio.run(main(apply=parsed[0], belt=parsed[1])))
