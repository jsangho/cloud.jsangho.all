# 선수 사진 — 출처와 못 구한 선수 명단 (2026-12-29 갱신)

선수 사진은 위키미디어 공용의 **자유 라이선스 사진만** 쓴다. WWE 공식 프로필 사진은 저작물이라
쓰지 않는다. 받는 도구는 `scripts/fetch_wrestler_photos.py`, 결과는 `www/public/wrestlers/`와
`www/lib/wrestler-photos.json`(작가·라이선스 포함)이다.

- 명부 기준 조회수 대상 159명(방출된 Brutus Creed 제외) 중 **125명이 사진 있음**.
- 아래 **34명은 사진이 없다**(화면은 빈 원).

## 0. 자유 사진이 없는 선수는 wwe.com 프로필 사진을 핫링크한다 (2026-12-29 사용자 결정)

자유 사진을 끝내 못 구한 34명 **전원**은 WWE 공식 사진을 보여 준다(30명은 wwe.com 프로필, 4명은 아래 수동 지정).

**2026-12-29 추가 — 기록 목록(162명)에만 있고 명부에 없던 7명.** Angelo Dawkins·Brock Lesnar·Montez Ford 는 위키백과 자유 사진(Montez Ford 는 무대 사진이 아니라 정장 사진), Cutler James·Kale Dixon·NARAKU·Skylar Raye 는 wwe.com 프로필이다. 기록 목록 162명 전원에 사진이 있다.
**파일을 받아 올리지 않는다** — 주소만 `www/lib/wrestler-photos-wwe.json` 에 두고 화면이
wwe.com 서버의 이미지를 그대로 부른다(`referrerPolicy="no-referrer"`). 출처 줄은 「사진: WWE.com」,
이름은 선수의 wwe.com 프로필로 간다. 생성: `scripts/fetch_wwe_profile_photos.py`.

- 자유 사진이 있으면 그쪽이 우선이다. 자유 사진을 새로 구하면 WWE 쪽은 자동으로 가려진다.
- WWE 사진은 저작물이다. 사용자에게 위험(신고 시 내려야 함)을 설명했고, 사본을 올리는 것보다
  위험이 낮은 핫링크로 정했다. **신고·요청이 오면 이 JSON 을 비우면 된다.**
- wwe.com 이 프로필 사진을 바꾸면 옛 주소가 죽을 수 있다 → 가끔 스크립트를 다시 돌린다.
- wwe.com 프로필 사진이 없던 4명은 눈으로 골라 스크립트의 `MANUAL` 에 적었다:
  - Cappuccino Jones — WWE Evolve 소속이라 프로필이 없다. WWE ID 리크루트 사이트의 선수 사진.
  - Layla Diggs·Tate Wilder — NXT 경기 예고 그래픽. 가로로 길어 `position` 으로 그 선수 쪽
    끝을 보여 준다(흑백이고 NXT 로고 일부가 보인다).
  - Reina Volcán — 프로필 페이지가 비공개(403)라 데뷔전 하이라이트 영상 대표 이미지에서
    `crop` 으로 얼굴만 키웠다. 상대 Skylar Raye 는 프로필 사진으로 대조해 구별했다.
- **못 찾은 선수는 없다.** Reina Volcán 의 프로필이 공개되면 `MANUAL` 에서 빼고 다시 돌린다.
- 비상업 조건: 사용자는 광고·유료 기능 없이 개인 도메인에만 쓴다. CC NC 사진을 넣게 되면
  이 전제가 깨질 때 빼야 한다.

## 1. 2026-12-29에 파일을 직접 지정해 넣은 5명

위키 문서 대표 사진이 비자유라 빠졌거나 본인이 아니었던 선수다. 본인·라이선스를 눈으로
확인하고 `fetch_wrestler_photos.py` 의 `PINNED` 에 파일을 적었다.

| 선수        | 파일 (Commons)                         | 라이선스  | 확인 근거                                      |
| ----------- | -------------------------------------- | --------- | ---------------------------------------------- |
| Angel       | `Angel Garza, WrestleMania XL.jpg`     | CC BY 4.0 | 설명·분류(Garza Jr.)                           |
| Liv Morgan  | `Liv Morgan August 2024 (cropped).jpg` | CC BY 2.0 | 설명·분류                                      |
| Lizzy Rain  | `Lizzy Rain in September 2026.webp`    | CC BY 2.5 | 설명                                           |
| Lola Vice   | `Lola Vice 2026.jpg`                   | CC0       | 설명 — **업로더 자작 CC0, 출처 확인이 약하다** |
| Kiana James | `Kiana james.jpg`                      | CC0       | 프랑스어 위키백과 문서의 대표 사진             |

`PINNED` 사진에 Commons 삭제 신청이 붙으면 빼야 한다. 가끔 파일 페이지를 확인한다.

## 2. 2026-12-29에 WWE 무대 사진으로 바꾼 20명

원칙: **본인 사진이어도 WWE 무대·행사가 아니면 WWE 사진으로 바꾼다. 대체 사진이 없으면 지금
사진을 둔다**(빈 칸으로 만들지 않는다). 전부 `PINNED` 에 있다.

AJ Lee · Austin Theory · Becky Lynch · Big Cass · Brie Bella · CM Punk · Chelsea Green ·
Damian Priest · Jade Cargill · Joe Hendry · Kevin Owens · Lash Legend · Logan Paul ·
Matt Cardona · Nikki Bella · Paige · Rey Mysterio · Rusev · Stephanie Vaquer · Tiffany Stratton

바꾸기 전에는 AEW·Impact·Stardom 시절 사진(Rusev=Miro, Paige=Saraya, Jade Cargill),
코믹콘 사복 사진(AJ Lee·CM Punk·Rey Mysterio) 등이었다.

### WWE 사진이 아닌데 바꾸지 못한 사진

대체할 WWE 자유 사진이 어디에도 없어 그대로 뒀다. 대부분 **WWE 이전 시절** 사진이다
(파일 이름이 옛 링네임 — Hikuleo·Brian Pillman Jr·Will Hobbs·Benjamin Carter 등).
WWE와 무관한 사진도 있다: Elijah Holyfield(대학 미식축구), Tavion Heights(아마추어 레슬링),
Danhausen(코믹콘). 단체 사진만 있던 Tama Tonga·Lince Dorado는 본인을 가려낼 수 없어 바꾸지 않았다.

### 의심 — 지금은 두지만 지켜볼 것

Jacy Jayne·Oba Femi 사진은 같은 Flickr 계정(`202897796@N07`, 표시 이름이 선수 이름
「saquonshugars」로 바뀌어 있다)에서 왔다. 방송 사진처럼 보이지만 Commons 의 자동 라이선스 검사
(FlickreviewR)는 통과했고 삭제 신청도 없다. 근거가 생기면 뺀다.

## 3. 후보를 확인하고 버린 것

| 선수                    | 후보                                    | 버린 이유                                                  |
| ----------------------- | --------------------------------------- | ---------------------------------------------------------- |
| Lucien Price            | `Lucien_Price_self_portrait.jpg`        | 1900년대 유화 자화상 — 동명이인                            |
| Kali Armstrong          | `Category:Kali Armstrong` 의 사진들     | 미 해군 함정 USNS Armstrong 명명식 — 동명이인              |
| Tatum Paxley            | `Captura de ecrã 2026-09-07 214711.png` | 인스타그램 등에서 가져온 캡처 — Commons 삭제 신청 중       |
| Jacy Jayne·Oba Femi     | 같은 계정의 Flickr 사진                 | Commons 에 이미 같은 사진이 있다 — 아래 「의심」           |
| 34명 전원               | Openverse 결과 중 Commons 파일 11장     | **전부 Commons 에서 삭제된 파일**(Openverse 색인이 낡았다) |
| Tama Tonga·Lince Dorado | 단체 사진                               | 본인을 가려낼 수 없다                                      |

## 4. 자유 사진이 없음 (34명)

2026-12-29에 이 경로를 다 봤다: 위키데이터 P18·P373 · Commons 분류(하위 분류 포함) · 파일 이름
접두 · Commons 묘사 대상 검색(`haswbstatement:P180=`) · Commons 전문 검색 · 다른 언어 위키백과의
자유 대표 사진 · **본명·옛 링네임·별칭**(위키데이터) · **Openverse**(Flickr 등 CC 사진) ·
**Commons WWE 대회 분류 전수**(2019년 이후 사진은 Commons 전체에 451장뿐이다).

Bronco Nima · Brooks Jensen · Cappuccino Jones · Channing "Stacks" Lorenzo · Chantel Monroe ·
Cruz Del Toro · Dion Lennox · EK Prosper · Elton Prince · Hank Walker · Izzi Dame ·
Jackson Drake · Kali Armstrong · Kam Hendrix · Karmen Petrovic · Kelani Jordan · Kendal Grey ·
Kit Wilson · Layla Diggs · Lucien Price · Myka Lockwood · Niko Vance · Osiris Griffin ·
Reina Volcán · Saquon Shugars · Sean Legacy · Shiloh Hill · Tank Ledger · Tate Wilder ·
Tatum Paxley · Thea Hail · Tristan Angels · Uriah Connors · Zaria

(Brooks Jensen·Elton Prince·Kit Wilson·Osiris Griffin처럼 위키 문서가 **팀 문서로 넘어가는**
선수는 위키데이터도 팀 항목이라 개인 사진이 나오지 않는다.)

Openverse 로 Flickr 까지 봤지만 34명은 0건이다 — NXT 신인은 자유 라이선스 사진 자체가 드물다.
남은 길은 사진가에게 직접 사용 허락을 받는 것뿐이다.

## 다시 찾을 때 알아 둘 것

- **Commons 전문 검색(`list=search`)은 자주 「too busy」를 낸다**(12-28엔 막혔고 12-29엔 느리게 됐다). 검색 엔진을 안 거치는 경로를 먼저 쓴다:
  위키데이터 `P18`·`P373`(묶어서 한 번에) → `list=categorymembers` → `list=allimages&aiprefix=`.
- **Openverse는 익명 한도를 넘기면 막힌다** → 2026-12-29에 등록했다. 자격은 저장소 밖
  `~/.openverse.json`(토큰 유효 12시간). **Openverse 의 Commons 결과는 이미 삭제된 파일일 수 있다**
  — 반드시 Commons 에서 현존을 확인한다.
- 위키미디어는 요청을 몰아 보내면 429를 낸다. 위키 문서·위키데이터 조회는 **여러 이름을 한
  요청에 묶어야** 빠르다(한 명씩 보내면 39명에 20분 이상).
