/**
 * WWE PLE. month가 null이면 일정 추후 공개(TBD).
 *
 * **2026 회차는 연도 없는 slug를 쓴다**(`royal-rumble`). 처음에 한 해만 다뤘기
 * 때문이고, 그 slug에 예측·결과가 이미 붙어 있어 바꾸지 않는다. **2027부터는 slug에
 * 연도(또는 회차)를 붙인다**(`royal-rumble-2027` · `wrestlemania-43`).
 */
export const WWE_PLE_YEAR = 2026 as const;

export type PleEvent = {
  month: number | null;
  year: number;
  slug: string;
  label: string;
  dateLabel: string | null;
  venue: string | null;
  highlight: string;
  /**
   * 목록·내비게이션에서 **감춘다**. 기본은 노출(`undefined`)이다.
   *
   * 올해 열리지 않는 대회를 지우는 대신 감추는 자리다. 지워 버리면 경기 카드·테마·
   * 상세와 그 대회에 달린 예측이 함께 사라지고, 나중에 열릴 때 전부 다시 만들어야
   * 한다. 데이터는 그대로 두고 화면에서만 빼면 **한 줄로 되돌릴 수 있다.**
   *
   * `undefined`(노출)와 `true`(감춤) 둘뿐이다 — `false`를 쓰지 않는 이유는 열한
   * 대회에 같은 줄을 붙이지 않기 위해서다.
   */
  unlisted?: true;
  /**
   * NXT 계열 대회. 기본은 메인 로스터(`undefined`)다.
   *
   * 로스터도 규모도 다른 대회가 레슬매니아·섬머슬램과 한 줄에 서면 목록이
   * 무엇을 말하는지 흐려진다. 그래서 `/ple`에서 **따로 선다** — 데이터는 한
   * 목록이고, 가르는 것은 화면이다(`unlisted`와 같은 방식).
   *
   * `undefined`(메인)와 `"nxt"` 둘뿐이다. 값을 늘리려면 먼저 그 칸이 화면 어디에
   * 설 자리가 있는지 정해야 한다 — 브랜드를 늘리는 것은 섹션을 늘리는 것이다.
   */
  brand?: "nxt";
};

export const WWE_PLE_MONTHLY_ORDER: readonly PleEvent[] = [
  {
    month: 1,
    year: WWE_PLE_YEAR,
    slug: "royal-rumble",
    label: "Royal Rumble",
    dateLabel: "1.31",
    venue: "사우디 리야드",
    highlight: "WrestleMania 42 출전권 걸림",
  },
  {
    month: 2,
    year: WWE_PLE_YEAR,
    slug: "elimination-chamber",
    label: "Elimination Chamber",
    dateLabel: "2.28",
    venue: "시카고",
    highlight: "챔버 우승자의 Mania 각",
  },
  {
    month: 3,
    year: WWE_PLE_YEAR,
    slug: "vengeance-day",
    label: "Vengeance Day",
    dateLabel: "3.7",
    venue: "올랜도 WWE PC",
    highlight: "NXT 상반기 분기점",
    brand: "nxt",
  },
  {
    month: 4,
    year: WWE_PLE_YEAR,
    slug: "stand-and-deliver",
    label: "Stand & Deliver",
    dateLabel: "4.4",
    venue: "미주리 체스터필드",
    highlight: "NXT 플래그십 PLE",
    brand: "nxt",
  },
  {
    month: 6,
    year: WWE_PLE_YEAR,
    slug: "great-american-bash",
    label: "The Great American Bash",
    dateLabel: "6.28",
    venue: "올랜도 WWE PC",
    highlight: "NXT 여름 시즌 개막",
    brand: "nxt",
  },
  {
    month: 8,
    year: WWE_PLE_YEAR,
    slug: "heatwave",
    label: "Heatwave",
    dateLabel: "8.30",
    venue: "텍사스 에딘버그",
    highlight: "NXT 한여름 대회",
    brand: "nxt",
  },
  {
    month: 9,
    year: WWE_PLE_YEAR,
    slug: "worlds-collide",
    label: "Worlds Collide",
    dateLabel: "9.26",
    venue: "일리노이 로즈몬트",
    // 위키 인포박스는 `promotion = WWE + Lucha Libre AAA Worldwide`,
    // `brand = Raw·SmackDown·NXT`다. 둘 다 사실인데 카드 절반이 루차 선수인
    // 이유를 설명하는 쪽은 AAA다 (rev 1376055676 확인).
    highlight: "WWE × AAA 공동 개최",
    brand: "nxt",
  },
  {
    month: 10,
    year: WWE_PLE_YEAR,
    slug: "halloween-havoc",
    label: "Halloween Havoc",
    dateLabel: "10.31",
    venue: "올랜도 WWE PC",
    highlight: "NXT 핼러윈 특집",
    brand: "nxt",
  },
  {
    month: 4,
    year: WWE_PLE_YEAR,
    slug: "wrestlemania",
    label: "WrestleMania 42",
    dateLabel: "4.18–19",
    venue: "라스베이거스",
    highlight: "시즌 최대 이벤트",
  },
  {
    month: 5,
    year: WWE_PLE_YEAR,
    slug: "backlash",
    label: "Backlash",
    dateLabel: "5.9",
    venue: "탬파",
    highlight: "WrestleMania 42 여파",
  },
  {
    month: 5,
    year: WWE_PLE_YEAR,
    slug: "clash-in-italy",
    label: "Clash in Italy",
    dateLabel: "5.31",
    venue: "토리노",
    highlight: "국제 PLE",
  },
  {
    month: 6,
    year: WWE_PLE_YEAR,
    slug: "night-of-champions",
    label: "Night of Champions",
    dateLabel: "6.27",
    venue: "리야드",
    highlight: "챔피언십 중심 PLE",
  },
  {
    month: 8,
    year: WWE_PLE_YEAR,
    slug: "summerslam",
    label: "SummerSlam",
    dateLabel: "8.1–2",
    venue: "미니애폴리스",
    highlight: "2 Nights",
  },
  {
    // WWE가 2026-06-08에 9.6 → 10.10으로 옮겼다. 사상 첫 10월 MITB이고,
    // 그래서 이 목록에서 유일하게 SummerSlam **뒤에** 온다.
    // 낡은 9.6을 두면 `parsePleStartDate`가 9월 7일부터 이 카드를 "종료"로 굳혀
    // 실제로는 한 달 넘게 남은 대회의 예측이 닫힌다.
    month: 10,
    year: WWE_PLE_YEAR,
    slug: "money-in-the-bank",
    label: "Money in the Bank",
    dateLabel: "10.10",
    venue: "뉴올리언스",
    highlight: "MITB 래더",
  },
  {
    month: 11,
    year: WWE_PLE_YEAR,
    slug: "crown-jewel",
    label: "Crown Jewel",
    dateLabel: "11.7",
    venue: "사우디 리야드",
    highlight: "리야드 실내 경기장",
  },
  {
    // 11.28 — 위키 인포박스로 확인했다(`Survivor Series: WarGames (2026)`
    // rev 1376063302). 예전에는 일정 미정이라 `month: null`이었다.
    month: 11,
    year: WWE_PLE_YEAR,
    slug: "survivor-series",
    label: "Survivor Series",
    dateLabel: "11.28",
    venue: "휴스턴",
    highlight: "팀 대항 시즌 피날레",
  },
  {
    month: 12,
    year: WWE_PLE_YEAR,
    slug: "wrestlepalooza",
    label: "Wrestlepalooza",
    dateLabel: "12.12",
    venue: "호주 퍼스",
    highlight: "첫 북미 밖 개최",
  },
  {
    month: null,
    year: WWE_PLE_YEAR,
    slug: "king-queen-of-the-ring",
    label: "King & Queen of the Ring",
    dateLabel: null,
    venue: null,
    highlight: "토너먼트 PLE",
    // 2026년에는 독립 PLE가 아니었다 — 6/1~6/27 토너먼트였고 결승은 Night of
    // Champions(6/27)에서 열렸다. **흡수는 이미 되어 있다**: 그 두 경기가
    // `night-of-champions` 카드의 `noc26-kotr`·`noc26-qotr`다.
    unlisted: true,
  },
  {
    month: null,
    year: WWE_PLE_YEAR,
    slug: "bad-blood",
    label: "Bad Blood",
    dateLabel: null,
    venue: null,
    highlight: "Hell in a Cell 중심",
    // 2026년에는 열리지 않는다(2026-09-22 확인). 데이터는 남기고 화면에서만 뺀다 —
    // 추후 열리면 이 한 줄을 지우면 된다.
    unlisted: true,
  },
  // ── 2027 ──────────────────────────────────────────────────────────────
  // 2026-12-28 기준 **발표된 것만** 넣었다(위키 「List of WWE pay-per-view and
  // livestreaming supercards」 2027 표). 나머지는 발표되면 더한다 — 날짜를 지어내지 않는다.
  {
    month: 2,
    year: 2027,
    slug: "royal-rumble-2027",
    label: "Royal Rumble 2027",
    dateLabel: "2.6",
    venue: "애리조나 글렌데일",
    highlight: "WrestleMania 43 출전권 걸림",
  },
  {
    month: 2,
    year: 2027,
    slug: "elimination-chamber-2027",
    label: "Elimination Chamber 2027",
    dateLabel: "2.27",
    venue: "뉴저지 뉴어크",
    highlight: "레슬매니아로 가는 마지막 관문",
  },
  {
    month: 4,
    year: 2027,
    slug: "stand-and-deliver-2027",
    label: "Stand & Deliver 2027",
    // 「4월」까지만 발표됐다. `dateLabel`에 점이 없으면 D-day를 세지 않는다.
    dateLabel: "4월",
    venue: "뉴욕 매디슨 스퀘어 가든",
    highlight: "레슬매니아 주간 NXT 대회",
    brand: "nxt",
  },
  {
    month: 4,
    year: 2027,
    slug: "wrestlemania-43",
    label: "WrestleMania 43",
    dateLabel: "4.10–11",
    venue: "사우디 리야드",
    highlight: "이틀짜리 대회 · 경기장 미정",
  },
] as const;

export type PleSlug = (typeof WWE_PLE_MONTHLY_ORDER)[number]["slug"];

/**
 * 화면에 내놓는 대회만. **목록·내비게이션은 전부 이것을 쓴다.**
 *
 * `WWE_PLE_MONTHLY_ORDER`는 데이터이고 이쪽이 표시용이다. 둘을 가르지 않으면
 * 감춘 대회가 어느 목록 하나에 남아 그 화면만 어긋난다.
 */
export const WWE_PLE_LISTED: readonly PleEvent[] = WWE_PLE_MONTHLY_ORDER.filter(
  (event) => !event.unlisted,
);

/**
 * 메인 로스터(Raw·SmackDown) 대회. `/ple` 본 보드와 피처드 카드가 이것을 쓴다.
 *
 * **둘은 `WWE_PLE_LISTED`를 나눠 가진다** — 합치면 원래 목록이고, 어느 쪽에도
 * 안 드는 대회는 없다. `brand` 값을 늘리면 이 자리에 세 번째 목록이 생긴다.
 */
export const WWE_PLE_MAIN: readonly PleEvent[] = WWE_PLE_LISTED.filter(
  (event) => event.brand !== "nxt",
);

/** NXT 계열 대회. `/ple` 아래 별도 섹션이 이것을 쓴다. */
export const WWE_PLE_NXT: readonly PleEvent[] = WWE_PLE_LISTED.filter(
  (event) => event.brand === "nxt",
);

/** 서버가 준 대회 행이 NXT 계열인가 — DB에는 브랜드 칸이 없다. */
export function isNxtPle(slug: string): boolean {
  return getPleBySlug(slug)?.brand === "nxt";
}

/**
 * 서버가 준 대회 행을 걸러낼 때 쓴다 — DB에는 감춘 대회도 그대로 있다.
 *
 * **카탈로그에 없는 slug는 노출로 본다.** 서버가 우리가 모르는 대회를 새로 알려
 * 왔다면 그것을 감추는 것이 아니라 보여 주는 쪽이 맞다.
 */
export function isPleListed(slug: string): boolean {
  return getPleBySlug(slug)?.unlisted !== true;
}

export function isPleTbd(ple: PleEvent): boolean {
  return ple.month === null;
}

export function formatPleMonth(month: number | null): string {
  return month === null ? "TBD" : `${month}월`;
}

export function formatPleSchedule(ple: PleEvent): string {
  if (isPleTbd(ple)) {
    return "일정 추후 공개";
  }
  const datePart = ple.dateLabel ? `📅 ${ple.dateLabel}` : null;
  if (datePart && ple.venue) {
    return `${datePart} | ${ple.venue}`;
  }
  return datePart ?? ple.venue ?? "";
}

export function getPleBySlug(slug: string) {
  return WWE_PLE_MONTHLY_ORDER.find((e) => e.slug === slug);
}

/** PLE 카드 시그니처 테마 (slug → CSS modifier) */
export const PLE_THEME_CLASS: Record<string, string> = {
  "royal-rumble": "ple-card--royal-rumble",
  "elimination-chamber": "ple-card--elimination-chamber",
  wrestlemania: "ple-card--wrestlemania",
  "stand-and-deliver": "ple-card--nxt",
  backlash: "ple-card--backlash",
  "clash-in-italy": "ple-card--international",
  "night-of-champions": "ple-card--champions",
  summerslam: "ple-card--summerslam",
  "money-in-the-bank": "ple-card--mitb",
  "royal-rumble-2027": "ple-card--royal-rumble",
  "elimination-chamber-2027": "ple-card--elimination-chamber",
  "stand-and-deliver-2027": "ple-card--nxt",
  "wrestlemania-43": "ple-card--wrestlemania",
};

export type PleStatusVariant = "deadline" | "done" | "ended" | "open" | "tbd";

export type PleStatusBadge = {
  label: string;
  variant: PleStatusVariant;
};

function parsePleStartDate(ple: PleEvent): Date | null {
  if (!ple.dateLabel) return null;
  const first = ple.dateLabel.split("–")[0]?.trim() ?? "";
  const [monthStr, dayStr] = first.split(".");
  const month = Number(monthStr);
  const day = Number(dayStr);
  if (!month || !day) return null;
  return new Date(ple.year, month - 1, day, 23, 59, 59);
}

function daysUntil(date: Date): number {
  const now = new Date();
  const start = new Date(now.getFullYear(), now.getMonth(), now.getDate());
  const end = new Date(date.getFullYear(), date.getMonth(), date.getDate());
  return Math.ceil((end.getTime() - start.getTime()) / (1000 * 60 * 60 * 24));
}

/** 카드 뱃지용 예측 상태 (날짜 기반; 참여 완료는 클라이언트에서 덮어씀) */
export function getPleStatusBadge(ple: PleEvent): PleStatusBadge {
  if (isPleTbd(ple)) {
    return { label: "일정 대기", variant: "tbd" };
  }

  const eventDate = parsePleStartDate(ple);
  if (!eventDate) {
    return { label: "예측 가능", variant: "open" };
  }

  const days = daysUntil(eventDate);
  if (days < 0) {
    return { label: "종료", variant: "ended" };
  }
  if (days <= 3) {
    return { label: `D-${days} 마감임박`, variant: "deadline" };
  }
  return { label: "예측 가능", variant: "open" };
}

/** 대회 첫날 `YYYY-MM-DD` — 날짜 미정이면 `null`. */
export function getPleStartIso(ple: PleEvent): string | null {
  const date = parsePleStartDate(ple);
  if (!date) return null;
  const mm = String(date.getMonth() + 1).padStart(2, "0");
  const dd = String(date.getDate()).padStart(2, "0");
  return `${date.getFullYear()}-${mm}-${dd}`;
}

/** 이벤트까지 남은 일수 (오늘 0, 지났으면 음수, 날짜 미정이면 null) */
export function getPleCountdownDays(ple: PleEvent): number | null {
  const eventDate = parsePleStartDate(ple);
  if (!eventDate) return null;
  return daysUntil(eventDate);
}

/**
 * 대회 고유색 — `globals.css`의 PLE 이벤트 팔레트(DESIGN.md §2 「PLE Event Palette」)를
 * 가리키는 **RGB 트리플릿 변수 이름**. 목록 카드의 왼쪽 띠가 쓴다.
 *
 * 팔레트가 정의된 대회만 적는다. 없는 대회는 띠를 그리지 않는다 — 색을 새로 만들지
 * 않는다(§7). 2027 회차는 같은 대회의 색을 쓴다.
 */
const PLE_ACCENT_VAR: Record<string, string> = {
  "royal-rumble": "--ple-royal-rumble-500",
  "royal-rumble-2027": "--ple-royal-rumble-500",
  "elimination-chamber": "--ple-elimination-chamber-600",
  "elimination-chamber-2027": "--ple-elimination-chamber-600",
  wrestlemania: "--ple-wrestlemania-500",
  "wrestlemania-43": "--ple-wrestlemania-500",
  summerslam: "--ple-summerslam-600",
  "money-in-the-bank": "--ple-mitb-500",
  "night-of-champions": "--ple-champions-500",
};

export function getPleAccentVar(slug: string): string | undefined {
  return PLE_ACCENT_VAR[slug];
}

export function getPleThemeClass(slug: string): string | undefined {
  return PLE_THEME_CLASS[slug];
}

/** 그리드 상단에 크게 강조할 이벤트 — 마감임박 우선, 없으면 가장 가까운 예측 가능 이벤트.
 *
 * **기본값이 메인 로스터다.** NXT 대회가 더 가깝다는 이유로 본 보드 맨 위에 서면
 * 따로 세워 둔 섹션이 무의미해진다.
 */
export function pickFeaturedPle(events: readonly PleEvent[] = WWE_PLE_MAIN): PleEvent | null {
  const upcoming = events
    .map((event) => ({ event, badge: getPleStatusBadge(event) }))
    .filter(({ badge }) => badge.variant === "deadline" || badge.variant === "open");

  if (upcoming.length === 0) return null;

  const deadline = upcoming.find(({ badge }) => badge.variant === "deadline");
  return (deadline ?? upcoming[0]).event;
}
