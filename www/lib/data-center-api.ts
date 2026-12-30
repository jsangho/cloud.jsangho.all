import { apiBaseUrl, requestTimeoutMs } from "@/lib/api";
import { isPleListed } from "@/lib/wwe-ple";

/**
 * 데이터 센터 API 클라이언트 (Phase 2).
 *
 * **원본은 DB다.** 홈 KPI가 쓰는 `/ple-matches/competitors`(정적 로스터 166명)와 달리
 * 여기 숫자는 `wrestlers`·`ple_matches`·`title_acquisitions`를 센 값이다 — 둘은 다른
 * 뜻이라 어느 한쪽에 맞춰 보정하지 않는다.
 *
 * 못 받으면 `null`을 돌려준다. 화면은 그 자리를 비우고, **0으로 채우지 않는다.**
 */
const dataCenterBaseUrl = `${apiBaseUrl}/api/data-center`;

export type DataCenterCounts = {
  wrestlers: number;
  matches: number;
  finishedMatches: number;
  events: number;
  finishedEvents: number;
  championshipBelts: number;
  titleAcquisitions: number;
};

export type DataCenterMatch = {
  eventSlug: string;
  eventLabel: string;
  month: number | null;
  year: number;
  matchKey: string;
  title: string;
  format: string;
  status: string;
  participants: string[];
  /** 승자를 못 되짚으면 `null`이다 — 태그 경기에 흔하다. */
  winnerName: string | null;
  isTitleMatch: boolean;
};

export type DataCenterOverview = {
  counts: DataCenterCounts;
  recentMatches: DataCenterMatch[];
};

export type DataCenterWrestler = {
  name: string;
  brand: string | null;
  realName: string | null;
  birthDate: string | null;
  /** 실제 출생지. */
  birthPlace: string | null;
  /** 방송이 부르는 연고지. `|`로 여럿일 수 있다. */
  billedFrom: string | null;
  /** 둘이 다른가. **`null`은 비교 불가**이고 "같다"가 아니다. */
  hometownDiffers: boolean | null;
  finisher: string | null;
  stableTeam: string | null;
  matches: number;
  wins: number;
  losses: number;
  /** 끝난 경기가 없으면 `null` — 0이 아니다. */
  winRate: number | null;
  titles: number;
};

export type WrestlerPage = {
  items: DataCenterWrestler[];
  total: number;
  page: number;
  size: number;
  /** DB에 실제로 있는 브랜드만 온다 — 목록을 화면에 박지 않는다. */
  brands: string[];
  /** 소개 연고지가 실제와 다른 선수 수 — **검색·브랜드와 무관한 전체 수**다. */
  hometownDiffersTotal: number;
};

export type EventOption = { slug: string; label: string };

export type MatchPage = {
  items: DataCenterMatch[];
  total: number;
  page: number;
  size: number;
  events: EventOption[];
};

export type BeltStat = {
  beltName: string;
  reigns: number;
  holders: number;
  topHolder: string | null;
  topHolderReigns: number;
  /** 이 집계에 합쳐진 옛 이름. 없으면 빈 배열이다. */
  formerNames: string[];
};

/** 현 벨트로 이어지지 않아 집계에서 뺀 이름 — 화면이 사유를 그대로 적는다. */
export type ExcludedBelt = { beltName: string; reigns: number; reason: string };

export type HolderStat = { name: string; reigns: number; belts: number };

/**
 * **`belts`는 지금 있는 벨트만** 담는다 (20종 · 현 챔피언 보드 기준).
 * `totalAcquisitions`·`holderCount`·`topHolders`는 폐지 벨트까지 포함한 전체 기록이라
 * 범위가 다르다 — 화면이 그 차이를 적는다.
 */
export type ChampionshipStats = {
  totalAcquisitions: number;
  beltCount: number;
  holderCount: number;
  belts: BeltStat[];
  topHolders: HolderStat[];
  excludedBelts: ExcludedBelt[];
};

/** 획득 한 건. `beltName`은 **그때 불리던 이름**이다. */
export type BeltReign = { competitorName: string; beltName: string; wonAt: string };

export type BeltHolder = { name: string; reigns: number; history: BeltReign[] };

export type BeltDetail = {
  beltName: string;
  formerNames: string[];
  reigns: number;
  holderCount: number;
  holders: BeltHolder[];
};

export type EventStat = {
  slug: string;
  label: string;
  month: number | null;
  year: number;
  matches: number;
  finished: number;
  titleMatches: number;
  multiMatches: number;
};

export type BrandCount = { brand: string; wrestlers: number };

export type RatedWrestler = {
  name: string;
  wins: number;
  losses: number;
  winRate: number;
};

/** 첫 벨트를 든 나이. **추론이 없다** — 생일과 획득일 둘 다 기록된 값이다. */
export type FirstBeltAge = {
  name: string;
  age: number;
  wonOn: string;
  beltName: string;
};

export type DataCenterAnalytics = {
  events: EventStat[];
  brands: BrandCount[];
  singlesMatches: number;
  multiMatches: number;
  titleMatches: number;
  nonTitleMatches: number;
  topWinRates: RatedWrestler[];
  /** 승률 순위에 오르는 최소 경기 수. **화면이 이 숫자를 함께 적는다.** */
  minMatchesForRate: number;
  firstBeltAges?: FirstBeltAge[];
  /** 첫 벨트 연령이 계산된 사람 수. */
  firstBeltAgeSample?: number;
  /** 분모 — 타이틀 보유자 전원. 생일을 모르는 레전드가 있어 sample보다 크다. */
  firstBeltTitleHolders?: number;
};

/** 다가오는 생일 한 건. `age`는 **그 생일에 맞이할** 나이다. */
export type Birthday = {
  name: string;
  /** 선수는 브랜드, 비선수는 CSV 구역(`Executives` 등). */
  group: string | null;
  kind: "wrestler" | "staff";
  /** 비선수만 있다 — `Commentator` 등. */
  role: string | null;
  /** `MM-DD` */
  monthDay: string;
  birthDate: string;
  /** **`null`이면 태어난 해를 모른다** — 그 사람도 목록에는 선다. */
  age: number | null;
  /** 오늘이면 0. */
  daysAway: number;
};

export type BirthdayBoard = {
  /** 서버가 KST로 센 오늘. 클라이언트 시계를 믿지 않는다. */
  today: string;
  entries: Birthday[];
  /** 생일을 아는 사람 수 / 명부 전체 — 선수와 비선수가 함께 들어간다. */
  dated: number;
  total: number;
};

async function getJson<T>(path: string): Promise<T | null> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), requestTimeoutMs);
  try {
    const res = await fetch(`${dataCenterBaseUrl}${path}`, { signal: controller.signal });
    if (!res.ok) return null;
    return (await res.json()) as T;
  } catch {
    return null;
  } finally {
    clearTimeout(timer);
  }
}

export async function fetchDataCenterOverview(): Promise<DataCenterOverview | null> {
  const [overview, analytics] = await Promise.all([
    getJson<DataCenterOverview>("/overview"),
    getJson<DataCenterAnalytics>("/analytics"),
  ]);
  if (!overview) return null;
  // 서버 합계에는 감춘 대회가 섞여 있다(`onlyListedEvents` 참고). 그 몫을 뺀다 —
  // 대회별 통계를 못 받았으면 서버 값을 그대로 둔다. 감춘 대회는 끝난 적이 없어
  // 「끝난 대회」 수는 손대지 않는다.
  const hidden = analytics?.events.filter((e) => !isPleListed(e.slug)) ?? [];
  const sum = (pick: (e: EventStat) => number) => hidden.reduce((n, e) => n + pick(e), 0);
  return {
    ...overview,
    counts: {
      ...overview.counts,
      events: overview.counts.events - hidden.length,
      matches: overview.counts.matches - sum((e) => e.matches),
      finishedMatches: overview.counts.finishedMatches - sum((e) => e.finished),
    },
  };
}

export function fetchWrestlerPage(options?: {
  q?: string;
  brand?: string;
  /** `"differs"`면 소개 연고지가 실제와 다른 선수만. */
  hometown?: string;
  page?: number;
  size?: number;
}): Promise<WrestlerPage | null> {
  const params = new URLSearchParams();
  if (options?.q?.trim()) params.set("q", options.q.trim());
  if (options?.brand?.trim()) params.set("brand", options.brand.trim());
  if (options?.hometown?.trim()) params.set("hometown", options.hometown.trim());
  if (options?.page) params.set("page", String(options.page));
  if (options?.size) params.set("size", String(options.size));
  const query = params.toString();
  return getJson<WrestlerPage>(`/wrestlers${query ? `?${query}` : ""}`);
}

/**
 * 선수 이름 → 소속 브랜드. 명부 전체를 100명씩(서버 상한) 받아 만든다 — 기록 목록처럼
 * 이름만 가진 화면이 브랜드를 붙이고 거를 때 쓴다. 명부의 모든 선수가 들어가고, 브랜드가
 * 빈 선수는 `null` 이다 — 그래서 `byName.has` 가 곧 「명부에 있다」다.
 * `brands` 는 명부에 실제로 있는 브랜드 순서 그대로다.
 */
export async function fetchWrestlerBrands(): Promise<{
  byName: Map<string, string | null>;
  brands: string[];
} | null> {
  const first = await fetchWrestlerPage({ size: 100 });
  if (!first) return null;
  const pages = [first];
  const pageCount = Math.ceil(first.total / 100);
  for (let page = 2; page <= pageCount; page += 1) {
    const next = await fetchWrestlerPage({ size: 100, page });
    if (!next) return null;
    pages.push(next);
  }
  const byName = new Map<string, string | null>();
  for (const row of pages.flatMap((p) => p.items)) byName.set(row.name, row.brand);
  return { byName, brands: first.brands };
}

export function fetchMatchPage(options?: {
  event?: string;
  competitor?: string;
  status?: string;
  page?: number;
  size?: number;
}): Promise<MatchPage | null> {
  const params = new URLSearchParams();
  if (options?.event?.trim()) params.set("event", options.event.trim());
  if (options?.competitor?.trim()) params.set("competitor", options.competitor.trim());
  if (options?.status?.trim()) params.set("status", options.status.trim());
  if (options?.page) params.set("page", String(options.page));
  if (options?.size) params.set("size", String(options.size));
  const query = params.toString();
  return getJson<MatchPage>(`/matches${query ? `?${query}` : ""}`);
}

export function fetchChampionshipStats(): Promise<ChampionshipStats | null> {
  return getJson<ChampionshipStats>("/championships");
}

/** 벨트 하나의 획득 이력. **현 챔피언 보드가 쓰는 이름**으로 묻는다 — 옛 이름은 404다. */
export function fetchBeltDetail(beltName: string): Promise<BeltDetail | null> {
  return getJson<BeltDetail>(`/championships/${encodeURIComponent(beltName)}`);
}

export async function fetchDataCenterAnalytics(): Promise<DataCenterAnalytics | null> {
  const analytics = await getJson<DataCenterAnalytics>("/analytics");
  return analytics && onlyListedEvents(analytics);
}

/**
 * 감춘 대회(`unlisted` — 2026 Bad Blood·King & Queen)를 대회 통계에서 뺀다 (2026-12-30).
 *
 * DB에는 그 대회의 경기 행이 남아 있어(데이터는 남기고 화면에서만 뺀다는 결정) 서버
 * 합계에 섞여 들어왔다 — 열리지 않은 대회가 「5경기 · 종료 0」으로 서고, K&Q 두 경기는
 * Night of Champions 카드와 겹쳐 두 번 세어졌다. 경기 합계는 **남은 대회에서 다시 센다.**
 */
function onlyListedEvents(analytics: DataCenterAnalytics): DataCenterAnalytics {
  const hidden = analytics.events.filter((e) => !isPleListed(e.slug));
  if (hidden.length === 0) return analytics;
  const minus = (pick: (e: EventStat) => number) => hidden.reduce((n, e) => n + pick(e), 0);
  const hiddenMulti = minus((e) => e.multiMatches);
  const hiddenTitle = minus((e) => e.titleMatches);
  const hiddenAll = minus((e) => e.matches);
  return {
    ...analytics,
    events: analytics.events.filter((e) => isPleListed(e.slug)),
    multiMatches: analytics.multiMatches - hiddenMulti,
    singlesMatches: analytics.singlesMatches - (hiddenAll - hiddenMulti),
    titleMatches: analytics.titleMatches - hiddenTitle,
    nonTitleMatches: analytics.nonTitleMatches - (hiddenAll - hiddenTitle),
  };
}

/** 승률 표기 — **`null`이면 대시**다. 0%로 그리면 "다 졌다"로 읽힌다. */
/** 역대 PLE 순위표 한 줄. `value`는 승수·경기 수·햇수(정수)이거나 승률(0~1)이다. */
export type PleLeaderRow = {
  name: string;
  value: number;
  wins: number;
  losses: number;
  draws: number;
};

/** 역대 PLE 순위표 하나 — 위키 결과표 기준, 지금 명부의 선수만. */
export type PleLeaderboard = {
  key: string;
  title: string;
  /** 무엇을 세는가 — 화면이 제목 아래 그대로 적는다. */
  note: string;
  rows: PleLeaderRow[];
};

export function fetchPleLeaderboards(): Promise<PleLeaderboard[] | null> {
  return getJson<PleLeaderboard[]>("/ple-leaderboards");
}

export function formatWinRate(rate: number | null): string {
  if (rate === null) return "—";
  return `${Math.round(rate * 100)}%`;
}

export function fetchBirthdays(limit = 5): Promise<BirthdayBoard | null> {
  return getJson<BirthdayBoard>(`/birthdays?limit=${limit}`);
}

/** `MM-DD` → `10.15`. 연도를 안 붙이는 이유는 이 값이 "다가오는 날짜"라서다. */
export function formatMonthDay(monthDay: string): string {
  const [month, day] = monthDay.split("-");
  return `${Number(month)}.${Number(day)}`;
}

/** D-0은 「오늘」, 나머지는 `D-3`. 숫자만 쓰면 오늘이 D-0으로 묻힌다. */
export function formatDaysAway(daysAway: number): string {
  return daysAway === 0 ? "오늘" : `D-${daysAway}`;
}

export type OriginCount = {
  name: string;
  count: number;
  /** 그 지역 출신 선수 이름. 지역을 누르면 명단으로 펼친다. */
  members: string[];
};

export type Origins = {
  countries: OriginCount[];
  usStates: OriginCount[];
  /** 미국 사람인데 주를 모르는 수. */
  usStateUnknown: number;
  /** 출신을 아는 사람 / 전체 — **화면이 이 분모를 적는다.** */
  located: number;
  total: number;
};

export function fetchOrigins(): Promise<Origins | null> {
  return getJson<Origins>("/origins");
}

export type Trainers = {
  groups: OriginCount[];
  /** 학교·센터로 판정된 이름 — 사람과 갈라 적기 위한 표시다. */
  institutions: string[];
  known: number;
  total: number;
};

export function fetchTrainers(): Promise<Trainers | null> {
  return getJson<Trainers>("/trainers");
}

export type StaffMember = {
  name: string;
  /** 한글 링네임 — 관계자 표는 이 칸이 100% 차 있다. */
  koreanName: string | null;
  group: string | null;
  role: string | null;
  /** 링에 섰던 사람인가. */
  formerWrestler: boolean;
};

export type StaffDirectory = {
  members: StaffMember[];
  /** (구역, 인원) — CSV가 적은 조직도 순서 그대로다. */
  groups: { name: string; count: number }[];
  formerWrestlers: number;
  total: number;
};

export function fetchStaff(): Promise<StaffDirectory | null> {
  return getJson<StaffDirectory>("/staff");
}

/**
 * 벨트 역대 재위 한 줄 — 위키 타이틀 이력 문서에서 옮긴 값이다 (2026-12-28).
 * 획득 카탈로그(`BeltDetail`)와 **출처가 다르다** — 섞어서 세지 않는다.
 */
export type TitleReignRow = {
  order: number;
  /** 공석이면 `null`. */
  champion: string | null;
  isVacancy: boolean;
  reignNumber: number | null;
  /** ISO 날짜. 날이 없는 옛 기록은 `null`. */
  wonOn: string | null;
  /** 끝난 재위는 표의 값, 지금 재위는 `today`까지 센 값. 공석·모름은 `null`. */
  days: number | null;
  isCurrent: boolean;
  event: string | null;
  location: string | null;
};

export type TitleReignSummary = {
  reignCount: number;
  championCount: number;
  longest: { champion: string; days: number; isCurrent: boolean } | null;
  /** 동률이면 전부. */
  mostReigns: string[];
  mostReignsCount: number;
  /** 일수를 몰라 최장 재위 비교에서 빠진 재위 수. */
  undated: number;
};

export type BeltReigns = {
  beltName: string;
  today: string;
  sourceTitle: string | null;
  sourceRevision: string | null;
  /** 문서 순서(오래된 것부터). 이력을 못 옮긴 벨트는 빈 배열이다. */
  reigns: TitleReignRow[];
  summary: TitleReignSummary | null;
};

export function fetchBeltReigns(beltName: string): Promise<BeltReigns | null> {
  return getJson<BeltReigns>(`/championships/${encodeURIComponent(beltName)}/reigns`);
}

/** 위키 조회수 하루치. `day`는 UTC 기준 하루다(위키미디어가 그렇게 센다). */
export type PageviewPoint = { day: string; views: number };

export type WrestlerPageviews = {
  wrestlerName: string;
  start: string;
  /** 받아 둔 마지막 날 — 오늘이 아니다. */
  end: string;
  /** 값이 있는 날만. 빈 날을 0으로 채우지 않는다. */
  points: PageviewPoint[];
  weekTotal: number;
  /** `weekTotal`을 센 날 수(분모). 7보다 작으면 빠진 날이 있다. */
  weekDays: number;
};

/** 기록이 없으면 `null` (404). */
export function fetchWrestlerPageviews(name: string): Promise<WrestlerPageviews | null> {
  return getJson<WrestlerPageviews>(`/wrestlers/${encodeURIComponent(name)}/pageviews`);
}

/** 한 해의 PLE 전적. 통산 칸은 `year`가 0이다. 무승부·무효는 승률 분모에 넣지 않는다. */
export type PleYearRecord = {
  year: number;
  wins: number;
  losses: number;
  draws: number;
  /** 끝난 경기가 없으면 `null` — 0이 아니다. */
  winRate: number | null;
};

/** 역대 PLE 통산·연도별 전적 — 위키백과 대회 결과표에서 센다. */
export type PleCareerRecord = {
  name: string;
  articleTitle: string;
  total: PleYearRecord;
  /** 연도순. PLE에 나오지 않은 해는 없다. */
  years: PleYearRecord[];
};

/** 기록이 없으면 `null` (404). */
export function fetchWrestlerPleRecord(name: string): Promise<PleCareerRecord | null> {
  return getJson<PleCareerRecord>(`/wrestlers/${encodeURIComponent(name)}/ple-record`);
}

/** 그해 PLE 한 경기에 나온 사람. 명부 선수면 `wrestlerName`이 있다(기록 페이지 링크). */
export type PleMatchPerson = { name: string; wrestlerName: string | null };

export type PleYearMatch = {
  /** 영어 위키백과 대회 문서 제목 — `SummerSlam (2024)`. */
  eventTitle: string;
  /** 이 선수의 결과. */
  outcome: "win" | "loss" | "draw";
  winners: PleMatchPerson[];
  losers: PleMatchPerson[];
  /** 무승부·무효면 여기에 모두 — 편을 가를 수 없다. */
  drawn: PleMatchPerson[];
};

/** 그해 PLE 경기 목록 — 대회 순, 대회 안에서는 카드 순. */
export type PleYearMatches = { name: string; year: number; matches: PleYearMatch[] };

/** 그해 경기가 없으면 `null` (404). */
export function fetchWrestlerPleYearMatches(
  name: string,
  year: number,
): Promise<PleYearMatches | null> {
  return getJson<PleYearMatches>(`/wrestlers/${encodeURIComponent(name)}/ple-record/${year}`);
}

/** 선수 위키백과 프로필 — 정보 상자 몇 칸과 첫 문단의 한국어 요약(CC BY-SA, 출처 링크 필수). */
export type WrestlerWikiProfile = {
  name: string;
  title: string;
  url: string;
  revision: number | null;
  ringNames: string[];
  debut: string | null;
  retired: string | null;
  summaryKo: string | null;
  fetchedAt: string;
};

export function fetchWrestlerWiki(name: string): Promise<WrestlerWikiProfile | null> {
  return getJson<WrestlerWikiProfile>(`/wrestlers/${encodeURIComponent(name)}/wiki`);
}

/** 대회 위키백과 첫머리의 한국어 요약(CC BY-SA, 출처 링크 필수). */
export type EventWikiProfile = {
  slug: string;
  title: string;
  url: string;
  revision: number | null;
  summaryKo: string | null;
  fetchedAt: string | null;
};

export function fetchEventWiki(slug: string): Promise<EventWikiProfile | null> {
  return getJson<EventWikiProfile>(`/events/${encodeURIComponent(slug)}/wiki`);
}

/** 대회 전에 예측 자료(코퍼스)에 들어간 보도 중 그 경기 참가자를 제목에 언급한 것. */
export type PressArticle = { title: string; url: string; source: string; collectedAt: string };
export type EventPress = {
  slug: string;
  matches: { matchKey: string; articles: PressArticle[] }[];
};

export function fetchEventPress(slug: string): Promise<EventPress | null> {
  return getJson<EventPress>(`/events/${encodeURIComponent(slug)}/press`);
}

/** 그 주에 우리 DB에 남은 일 — 타이틀 변동·PLE. 없는 주가 많고 그게 정상이다. */
export type RiserTag = {
  kind: "title_won" | "title_lost" | "ple_win" | "ple_match";
  label: string;
  /** ISO 날짜 */
  on: string;
};

/** 그 주 허용 매체 RSS 헤드라인 중 제목에 선수 이름이 있는 것. */
export type RiserHeadline = {
  /** 매체 도메인(`www.fightful.com`) */
  source: string;
  title: string;
  url: string;
  /** ISO 시각(UTC) */
  publishedAt: string;
  /** 급상승 근거에서 이름을 찾은 곳 — `body`면 제목엔 없고 본문(RSS 요약)에만 나온다. 옛 서버는 안 준다. */
  matchedIn?: "title" | "body";
};

/** 위클리 리포트 · PLE 리포트 · 뉴스 — 서버 `headline_classifier`가 제목으로 가른다. */
export type HeadlineCategory = "weekly" | "ple" | "news";

/** 허용 매체 RSS에서 모은 헤드라인 한 줄. 본문은 없다 — 누르면 매체 원문으로 간다. */
export type Headline = RiserHeadline & {
  /** 기계 번역. 없으면 원문을 보여 준다. */
  titleKo?: string | null;
  category?: HeadlineCategory | null;
  /** 위클리면 쇼 이름, PLE면 대회 이름. */
  show?: string | null;
};

export type HeadlinePage = { items: Headline[]; total: number };

export function fetchHeadlines(options: {
  category?: HeadlineCategory;
  /** 제목에 이 이름이 온전한 낱말로 있는 것만. */
  name?: string;
  /** 발행일(UTC) 양 끝 포함 · `YYYY-MM-DD` */
  start?: string;
  end?: string;
  limit?: number;
  offset?: number;
}): Promise<HeadlinePage | null> {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(options)) {
    if (value !== undefined && value !== "") params.set(key, String(value));
  }
  return getJson<HeadlinePage>(`/headlines?${params.toString()}`);
}

/** 리포트 기사의 한국어 요약 — 원문을 서버가 읽어 AI 가 요약한 것. 본문 번역이 아니다. */
export type HeadlineSummary = {
  url: string;
  title: string;
  titleKo: string | null;
  source: string;
  summaryKo: string;
  generatedAt: string;
};

export type HeadlineSummaryResult =
  | { status: "ok"; summary: HeadlineSummary }
  | { status: "error"; message: string };

/** 요약을 처음 만들 때는 원문을 받고 모델을 부르므로 목록 요청보다 오래 기다린다. */
const SUMMARY_TIMEOUT_MS = 60_000;

export async function fetchHeadlineSummary(url: string): Promise<HeadlineSummaryResult> {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), SUMMARY_TIMEOUT_MS);
  try {
    const res = await fetch(
      `${dataCenterBaseUrl}/headlines/summary?url=${encodeURIComponent(url)}`,
      { signal: controller.signal },
    );
    if (res.ok) return { status: "ok", summary: (await res.json()) as HeadlineSummary };
    if (res.status === 404) {
      return { status: "error", message: "요약할 수 없는 기사입니다." };
    }
    // 서버가 짧은 한국어 문장을 detail 로 준다(원문 차단·생성 실패). 그 밖은 일반 문구.
    const body = (await res.json().catch(() => null)) as { detail?: unknown } | null;
    const detail = typeof body?.detail === "string" ? body.detail : null;
    return {
      status: "error",
      message: detail ?? "요약을 만들지 못했습니다. 잠시 뒤 다시 시도해 주세요.",
    };
  } catch {
    return {
      status: "error",
      message: "요약을 기다리다 시간이 지났습니다. 잠시 뒤 다시 시도해 주세요.",
    };
  } finally {
    clearTimeout(timer);
  }
}

export type PageviewRiser = {
  wrestlerName: string;
  currentViews: number;
  previousViews: number;
  /** `currentViews / previousViews` — 2.0이면 두 배. */
  ratio: number;
  /** 옛 서버는 안 준다 — 없으면 빈 목록으로 읽는다. */
  tags?: RiserTag[];
  /** 최신순 최대 셋. */
  headlines?: Headline[];
  /** 조회수를 센 영어 위키백과 문서 제목 — 선수 사진을 찾는 열쇠. 옛 서버는 안 준다. */
  articleTitle?: string | null;
};

export type PageviewRisers = {
  /** 표가 비었으면 넷 다 `null`이고 `risers`는 빈 배열이다. */
  currentStart: string | null;
  currentEnd: string | null;
  previousStart: string | null;
  previousEnd: string | null;
  /** 지난주 합계가 이 값 아래인 선수는 순위에 없다. */
  minBaseline: number;
  /** 비교 대상이 된 선수 수 — 순위의 분모. */
  compared: number;
  risers: PageviewRiser[];
};

/** 이번 주 주목도 급상승 — 받아 둔 마지막 날까지 이레 대 그 앞 이레. */
export function fetchPageviewRisers(limit = 10): Promise<PageviewRisers | null> {
  return getJson<PageviewRisers>(`/pageviews/risers?limit=${limit}`);
}
