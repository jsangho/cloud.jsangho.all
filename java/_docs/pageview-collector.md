# 위키 조회수 수집기 (Java)

KAYFABE 선수 위키 문서의 **일별 사람 조회수**를 `wiki_pageviews` 표에 모은다.
운영 서버 크론이 매일 06:30 UTC에 이 컨테이너를 한 번 돌린다.

같은 일을 하던 Python 스크립트(`fastapi/apps/kayfabe/scripts/collect_wrestler_pageviews.py`)는
**예비로 남겨 뒀다** — 규칙(제목 고르기·이어받기·드라이런)이 같으므로 어느 쪽을 돌려도 결과가 같다.
규칙을 바꿀 때는 **둘을 함께** 고친다.

## 구조 (헥사고날)

| 층 | 패키지 | 하는 일 |
|---|---|---|
| 도메인 | `domain` | `TitleChooser` — `이름 (wrestler)` 우선 · 동음이의/없음/문서 공유 제외. 외부 의존 0 |
| 앱 | `app` · `app.port` | `CollectPageviews` 유스케이스 · 포트 셋(제목 해석 · 조회수 · 저장소) |
| 어댑터 | `adapter.wiki` · `adapter.pg` | MediaWiki API · Wikimedia REST(`java.net.http`) · JDBC(PostgreSQL) |
| 조립 | `Main` | 인자 해석 · 배선 · 출력 |

표 스키마의 정본은 백엔드 alembic이다(`wiki_pageview_orm`). 이 앱은 표를 만들지 않는다.

## 실행

```bash
# 로컬 빌드·테스트 (JDK 21 + Maven)
cd java/pageview-collector && mvn -B package

# 운영 서버
docker build -t kayfabe-pageviews java/pageview-collector
docker run --rm -e DATABASE_URL="$(grep ^DATABASE_URL= fastapi/.env | cut -d= -f2-)" \
    kayfabe-pageviews [--days 90] [--apply]
```

기본은 드라이런이다. 접속값은 백엔드와 같은 `DATABASE_URL`(SQLAlchemy 형식)을 읽어 JDBC로 바꾼다 —
env 파일을 하나로 유지하는 원칙(루트 `CLAUDE.md`)을 따른다.
