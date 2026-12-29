# 선수 사진 — 못 구한 선수 명단 (2026-12-28)

선수 사진은 위키미디어 공용의 **자유 라이선스 사진만** 쓴다. WWE 공식 프로필 사진은 저작물이라
쓰지 않는다. 받는 도구는 `scripts/fetch_wrestler_photos.py`, 결과는 `www/public/wrestlers/`와
`www/lib/wrestler-photos.json`(작가·라이선스 포함)이다.

- 명부 기준 조회수 대상 160명 중 **120명이 사진 있음**.
- 아래 **39명은 사진이 없다**(화면은 빈 원). 방출된 Brutus Creed는 대상에서 뺐다.

## 1. 후보를 찾았지만 아직 넣지 않음 — 다음에 눈으로 확인하고 넣는다

위키 문서의 대표 사진(`pageimages`)이 비자유라 빠졌을 뿐, 공용에 본인 사진이 따로 있다.
넣기 전에 **본인인지, 라이선스가 자유인지** 파일 페이지에서 확인한다.

| 선수           | 후보 파일 (Commons)                                                         | 찾은 경로                                |
| -------------- | --------------------------------------------------------------------------- | ---------------------------------------- |
| Angel          | `Garza Jr BFG 17 crop.jpg`, `Angel Garza, WrestleMania XL.jpg`              | 위키데이터 P18 · 분류                    |
| Liv Morgan     | `Liv_Morgan_August_2024_(cropped).jpg`, `Liv_Morgan_Jan_2023_(cropped).jpg` | 파일 이름 접두                           |
| Lizzy Rain     | `Lizzy_Rain_in_September_2026.webp`                                         | 파일 이름 접두                           |
| Lola Vice      | `Lola_Vice_2026.jpg`                                                        | 파일 이름 접두                           |
| Lucien Price   | `Lucien_Price_self_portrait.jpg`                                            | 파일 이름 접두                           |
| Kali Armstrong | `Category:Kali Armstrong` 안의 해군 사진들                                  | 분류 — **동명이인 가능성 큼, 확인 필요** |

- Angel·Liv Morgan은 받은 뒤 걸러 낸 경우다(Angel=천사 조각상, Liv Morgan=1938년 사진).
  `fetch_wrestler_photos.py`의 `EXCLUDE`에 들어 있으니, 넣을 때는 파일을 직접 지정해야 한다.

## 2. 찾아봤지만 자유 사진이 없음 (19명)

위키데이터 P18 · Commons 분류 · 파일 이름 접두 세 경로 모두 0건.

Bronco Nima · Brooks Jensen · Cappuccino Jones · Channing "Stacks" Lorenzo · Chantel Monroe ·
Cruz Del Toro · Dion Lennox · EK Prosper · Elton Prince · Hank Walker · Izzi Dame ·
Jackson Drake · Kam Hendrix · Karmen Petrovic · Kelani Jordan · Kendal Grey · Kiana James ·
Kit Wilson · Layla Diggs

(Brooks Jensen·Elton Prince·Kit Wilson처럼 위키 문서가 **팀 문서로 넘어가는** 선수는
위키데이터도 팀 항목이라 개인 사진이 나오지 않는다.)

## 3. 아직 찾아보지 않음 (14명) — 수집을 중간에 멈췄다

Myka Lockwood · Niko Vance · Osiris Griffin · Reina Volcán · Saquon Shugars · Sean Legacy ·
Shiloh Hill · Tank Ledger · Tate Wilder · Tatum Paxley · Thea Hail · Tristan Angels ·
Uriah Connors · Zaria

## 다시 찾을 때 알아 둘 것

- **Commons 전문 검색(`list=search`)은 「too busy」로 막혔다.** 검색 엔진을 안 거치는 경로를 쓴다:
  위키데이터 `P18`·`P373`(묶어서 한 번에) → `list=categorymembers` → `list=allimages&aiprefix=`.
- **Openverse는 익명 한도를 넘기면 약 24시간 막힌다.** 등록(이메일 필요)하지 않았다.
- 위키미디어는 요청을 몰아 보내면 429를 낸다. 위키 문서·위키데이터 조회는 **여러 이름을 한
  요청에 묶어야** 빠르다(한 명씩 보내면 39명에 20분 이상).
