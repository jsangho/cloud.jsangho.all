import { pleEventsBaseUrl, requestTimeoutMs } from "@/lib/api";
import { shareInFlight } from "@/lib/share-in-flight";

export type PleAiRecord = {
  eventSlug: string;
  eventLabel: string;
  matchKey: string;
  matchTitle: string;
  aiPickName: string;
  winnerName?: string | null;
  correct: boolean;
  /** AI가 그 픽에 준 승률(0~1). 옛 서버는 안 준다. */
  winProbability?: number | null;
};

export type PleAiStats = {
  totalGraded: number;
  correct: number;
  incorrect: number;
  accuracyPercent: number | null;
  /** 채점된 경기 전체 (PLE·카드 순, API recent 필드) */
  recent: PleAiRecord[];
};

/** 홈의 KPI 띠와 성적표가 동시에 부른다 — 진행 중인 요청 하나를 나눠 쓴다. */
export function fetchPleAiStats(): Promise<PleAiStats | null> {
  return sharedFetchPleAiStats(undefined);
}

const sharedFetchPleAiStats = shareInFlight(async (_: undefined): Promise<PleAiStats | null> => {
  const controller = new AbortController();
  const timer = setTimeout(() => controller.abort(), requestTimeoutMs);
  try {
    const res = await fetch(`${pleEventsBaseUrl}/ai-stats`, {
      signal: controller.signal,
    });
    if (!res.ok) return null;
    return (await res.json()) as PleAiStats;
  } catch {
    return null;
  } finally {
    clearTimeout(timer);
  }
});
