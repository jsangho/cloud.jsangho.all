import { pleEventsBaseUrl, requestTimeoutMs } from "@/lib/api";
import { fetchDataCenterOverview } from "@/lib/data-center-api";
import { shareInFlight } from "@/lib/share-in-flight";
import { isPleListed } from "@/lib/wwe-ple";

/**
 * PLE 이벤트 목록과 KPI — **서버가 아는 것만 읽는다** (KAYFABE 2.0 §12).
 *
 * 지금까지 `/ple`과 홈은 정적 상수(`WWE_PLE_MONTHLY_ORDER`)와 날짜 계산만으로
 * 상태를 그렸다. 그러면 DB가 "끝났다"고 아는 대회도 화면에서는 날짜로 짐작한
 * 상태가 뜬다. 여기서 받는 `status`·`matchCount`가 그 원본이다.
 *
 * **API를 새로 만들지 않았다.** 아래 둘은 이미 있던 엔드포인트다 —
 * `GET /api/ple_events/events`와 `GET /api/ple-matches/competitors`.
 */
export type PleEventRow = {
  slug: string;
  label: string;
  month: number | null;
  year: number;
  /** 서버가 아는 상태 — `upcoming` · `live` · `finished` */
  status: string;
  matchCount: number;
};

/** 홈의 두 카드가 동시에 부른다 — 진행 중인 요청 하나를 나눠 쓴다. */
export function fetchPleEvents(): Promise<PleEventRow[]> {
  return sharedFetchPleEvents(undefined);
}

const sharedFetchPleEvents = shareInFlight(async (_: undefined): Promise<PleEventRow[]> => {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), requestTimeoutMs);
  try {
    const res = await fetch(`${pleEventsBaseUrl}/events`, { signal: controller.signal });
    if (!res.ok) return [];
    const data = (await res.json()) as PleEventRow[];
    return Array.isArray(data) ? data : [];
  } catch {
    return [];
  } finally {
    clearTimeout(timer);
  }
});

/**
 * 명부(`wrestlers` 표)의 선수 수 — 데이터 센터 개요와 **같은 값**이다.
 *
 * 예전에는 `/competitors` 목록의 길이를 셌는데, 그 목록은 기록 페이지의 **선택
 * 목록**이라 Evolve를 빼고 경기가 남은 방출자를 넣는다. 그래서 홈은 162,
 * 데이터 센터는 167로 같은 "선수 수"가 둘이었다(2026-12-28 발견).
 */
async function fetchRosterCount(): Promise<number | null> {
  const overview = await fetchDataCenterOverview();
  return overview?.counts.wrestlers ?? null;
}

export type KayfabeKpi = {
  events: number;
  matches: number;
  /** 서버 `status`가 `finished`인 대회 수와 그 대회들의 경기 수 — 날짜로 짐작하지 않는다. */
  finishedEvents: number;
  finishedMatches: number;
  wrestlers: number | null;
};

/**
 * 홈 KPI — **세는 것 말고는 아무것도 하지 않는다** (§12).
 *
 * 이벤트 수는 목록의 길이, 경기 수는 그 목록이 들고 온 `matchCount`의 합이다.
 * 없는 값을 추정하거나 예시 숫자로 채우지 않는다 — 못 받으면 그 타일은 안 그린다.
 */
export async function fetchKayfabeKpi(): Promise<KayfabeKpi | null> {
  const [all, wrestlers] = await Promise.all([fetchPleEvents(), fetchRosterCount()]);
  // 감춘 대회(열리지 않은 2026 Bad Blood · NOC 결승과 겹치는 K&Q)는 세지 않는다 (2026-12-30).
  const events = all.filter((e) => isPleListed(e.slug));
  if (events.length === 0) return null;
  const finished = events.filter((e) => e.status === "finished");
  return {
    events: events.length,
    matches: events.reduce((sum, e) => sum + (e.matchCount ?? 0), 0),
    finishedEvents: finished.length,
    finishedMatches: finished.reduce((sum, e) => sum + (e.matchCount ?? 0), 0),
    wrestlers,
  };
}
