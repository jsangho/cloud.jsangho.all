"""명부 밖 인물의 한글 표기 — 은퇴·레전드·타 단체 유명 선수와 경영진.

명부(`wrestlers`·`wwe_staff`)는 지금 WWE에 있는 사람만 담아서, 기사에 자주 나오는
존 시나·언더테이커 같은 이름이 영어로 남았다(2026-12-28 실측). 명부에 있는 이름은
여기 두지 않는다 — 명부가 우선한다.

**한 낱말이 일반 영어 단어와 같은 이름은 넣지 않는다**(Edge·Sting·Christian) — 제목의
"cutting edge"에도 걸린다. 그런 사람은 본명 쪽(Adam Copeland)으로 넣는다.
"""

LEGEND_NAMES_KO: dict[str, str] = {
    # 은퇴·레전드
    "John Cena": "존 시나",
    "The Undertaker": "언더테이커",
    "Undertaker": "언더테이커",
    "Stone Cold Steve Austin": "스톤 콜드 스티브 오스틴",
    "Steve Austin": "스티브 오스틴",
    "The Rock": "더 락",
    "Hulk Hogan": "헐크 호건",
    "Ric Flair": "릭 플레어",
    "Mick Foley": "믹 폴리",
    "Dusty Rhodes": "더스티 로즈",
    "Bret Hart": "브렛 하트",
    "Randy Savage": "랜디 새비지",
    "Ultimate Warrior": "얼티밋 워리어",
    "Roddy Piper": "로디 파이퍼",
    "Eddie Guerrero": "에디 게레로",
    "Umaga": "우마가",
    "Rikishi": "리키시",
    "Batista": "바티스타",
    "Kurt Angle": "커트 앵글",
    "Big Show": "빅 쇼",
    "Mark Henry": "마크 헨리",
    "Kane": "케인",
    "Kevin Nash": "케빈 내시",
    "Scott Hall": "스콧 홀",
    "Rob Van Dam": "롭 밴 댐",
    "Trish Stratus": "트리시 스트라투스",
    "Lita": "리타",
    "Bray Wyatt": "브레이 와이엇",
    "Ronda Rousey": "론다 로우지",
    "Tommy Dreamer": "토미 드리머",
    "Bully Ray": "불리 레이",
    "Big Cass": "빅 캐스",
    "Jim Ross": "짐 로스",
    "Jerry Lawler": "제리 롤러",
    "Jeff Jarrett": "제프 재럿",
    "Titus O'Neil": "타이터스 오닐",
    "Dwayne Johnson": "드웨인 존슨",
    # WWE 밖에서 활동 중이거나 계약이 끝난 선수
    "Brock Lesnar": "브록 레스너",
    "Goldberg": "골드버그",
    "AJ Styles": "AJ 스타일스",
    "Bobby Lashley": "바비 래슐리",
    "Natalya": "나탈리아",
    "Adam Copeland": "애덤 코플랜드",
    "Christian Cage": "크리스천 케이지",
    "Chris Jericho": "크리스 제리코",
    "Jon Moxley": "존 목슬리",
    "Bryan Danielson": "브라이언 대니엘슨",
    "Mercedes Moné": "머세데스 모네",
    "Kenny Omega": "케니 오메가",
    "Will Ospreay": "윌 오스프리",
    "Jeff Hardy": "제프 하디",
    "Matt Hardy": "맷 하디",
    "Mustafa Ali": "무스타파 알리",
    "MJF": "MJF",
    # WWE 계열 신인 — NXT·Evolve·LFG에 있지만 명부(메인 로스터 중심)에는 없다
    "Kendal Grey": "켄달 그레이",
    "Kendall Gray": "켄달 그레이",
    "Kidd Bandit": "키드 밴딧",
    "Tyra Mae Steele": "타이라 메이 스틸",
    "Harley Riggins": "할리 리긴스",
    "Sam Holloway": "샘 할로웨이",
    "Andi Summers": "앤디 서머스",
    "Kenzie": "켄지",
    "La Hiedra": "라 이에드라",
    "Leon Slater": "레온 슬레이터",
    "Xia Brookside": "시아 브룩사이드",
    # 매체 철자 오류 — 명부 이름은 Jacy Jayne
    "Jacey Jayne": "제이시 제인",
    # 경영진
    "Vince McMahon": "빈스 맥마흔",
    "Stephanie McMahon": "스테파니 맥마흔",
    "Shane McMahon": "셰인 맥마흔",
    "Dana White": "데이나 화이트",
    "Ari Emanuel": "아리 이매뉴얼",
}


#: 대소문자까지 맞아야 이름으로 보는 것 — 소문자 낱말과 같다. 「Rock Bottom」은 기술 이름이라
#: 뺀다(2026-12-28 실측: 「…Rock Appearance」가 「Rock 출연」으로 남았다).
CASE_SENSITIVE_NAMES_KO: dict[str, tuple[str, str]] = {
    "Rock": (r"(?<![A-Za-z])Rock(?![A-Za-z])(?! Bottom)", "더 락"),
}
