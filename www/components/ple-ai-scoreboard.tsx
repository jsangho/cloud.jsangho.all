"use client";

import { useEffect, useMemo, useState } from "react";
import { ChevronDown } from "lucide-react";
import { cn } from "@/lib/utils";
import { fetchPleAiStats, type PleAiRecord, type PleAiStats } from "@/lib/ple-ai-stats";
import {
  fetchAiPredictions,
  type AiPrediction,
  type AiPredictionsResult,
} from "@/lib/ple-ai-predictions";
import { AiReportDialog } from "@/components/ple/ai-report-dialog";
import { WWE_PLE_MONTHLY_ORDER } from "@/lib/wwe-ple";
import { getPleMatches } from "@/lib/wwe-ple-matches";

type PleAiGroup = {
  slug: string;
  label: string;
  rows: PleAiRecord[];
  correct: number;
  total: number;
};

type AiScoreboardUi = {
  sectionOpen: boolean;
  expandedSlug: string | null;
};

/** PLE별 예측 캐시. 펼친 대회만 담긴다 — 접힌 대회까지 미리 받지 않는다. */
type PredictionCache = Record<string, AiPredictionsResult | { status: "loading" }>;

/**
 * 「AI가 자신 있던 경기를 더 맞혔나」를 가르는 선 — AI가 준 승률 60%.
 * 선 하나를 정해 두고 양쪽을 분모와 함께 세운다. 선을 데이터에 맞춰 옮기지 않는다.
 */
const CONFIDENT_AT = 0.6;

type ConfidenceSplit = { high: { hit: number; n: number }; low: { hit: number; n: number } };

function splitByConfidence(records: PleAiRecord[]): ConfidenceSplit | null {
  const scored = records.filter((r) => r.winProbability != null);
  const high = scored.filter((r) => (r.winProbability ?? 0) >= CONFIDENT_AT);
  const low = scored.filter((r) => (r.winProbability ?? 0) < CONFIDENT_AT);
  // 한쪽이 비면 비교가 아니다 — 줄 자체를 내지 않는다.
  if (high.length === 0 || low.length === 0) return null;
  const hits = (rows: PleAiRecord[]) => rows.filter((r) => r.correct).length;
  return {
    high: { hit: hits(high), n: high.length },
    low: { hit: hits(low), n: low.length },
  };
}

const initialUi: AiScoreboardUi = {
  sectionOpen: false,
  expandedSlug: null,
};

function groupRecordsByPle(records: PleAiRecord[]): PleAiGroup[] {
  const map = new Map<string, PleAiGroup>();
  for (const row of records) {
    let group = map.get(row.eventSlug);
    if (!group) {
      group = {
        slug: row.eventSlug,
        label: row.eventLabel,
        rows: [],
        correct: 0,
        total: 0,
      };
      map.set(row.eventSlug, group);
    }
    group.rows.push(row);
    group.total += 1;
    if (row.correct) group.correct += 1;
  }

  const order = new Map(WWE_PLE_MONTHLY_ORDER.map((e, i) => [e.slug, i] as const));

  return [...map.values()]
    .map((group) => {
      const cardOrder = new Map(getPleMatches(group.slug).map((m, i) => [m.id, i] as const));
      const rows = [...group.rows].sort((a, b) => {
        const ai = cardOrder.get(a.matchKey) ?? 999;
        const bi = cardOrder.get(b.matchKey) ?? 999;
        return ai - bi;
      });
      return { ...group, rows };
    })
    .sort((a, b) => {
      const ai = order.get(a.slug) ?? 999;
      const bi = order.get(b.slug) ?? 999;
      if (ai !== bi) return ai - bi;
      return a.label.localeCompare(b.label);
    });
}

function AiMatchRow({ row, prediction }: { row: PleAiRecord; prediction?: AiPrediction }) {
  return (
    <li
      className={cn(
        "flex flex-col gap-1 rounded-lg border px-3 py-2.5 sm:flex-row sm:items-center sm:justify-between",
        row.correct
          ? "border-emerald-500/40 bg-emerald-50/60 dark:bg-emerald-950/25"
          : "border-red-400/35 bg-red-50/60 dark:bg-red-950/20",
      )}
    >
      <p className="min-w-0 truncate text-sm font-semibold text-stone-800 dark:text-stone-100">
        {row.matchTitle}
      </p>
      <div className="flex shrink-0 flex-wrap items-center gap-2 text-xs sm:text-sm">
        <span className="text-muted-foreground">
          AI: <span className="font-medium text-data">{row.aiPickName}</span>
        </span>
        {row.winnerName && (
          <span className="text-stone-500">
            실제: <span className="text-stone-700 dark:text-stone-300">{row.winnerName}</span>
          </span>
        )}
        <span
          className={cn(
            "rounded-full px-2 py-0.5 text-xs font-bold",
            row.correct
              ? "bg-emerald-100 dark:bg-emerald-900/70 text-emerald-700 dark:text-emerald-300"
              : "bg-red-100 dark:bg-red-900/60 text-red-700 dark:text-red-300",
          )}
        >
          {row.correct ? "적중" : "실패"}
        </span>
        {prediction && (
          <AiReportDialog
            slug={row.eventSlug}
            matchTitle={row.matchTitle}
            prediction={prediction}
          />
        )}
      </div>
    </li>
  );
}

function pickPrediction(
  entry: PredictionCache[string] | undefined,
  matchKey: string,
): AiPrediction | undefined {
  return entry?.status === "ready" ? entry.byMatch[matchKey] : undefined;
}

/** 근거를 못 불러온 것과 애초에 근거가 없는 것을 구분해 알려 준다. */
function GroupFooter({ entry }: { entry: PredictionCache[string] | undefined }) {
  if (!entry || entry.status === "loading") return null;

  if (entry.status === "error") {
    return <p className="mt-2 text-xs text-stone-500">분석 근거를 불러오지 못했습니다.</p>;
  }

  return null;
}

export function PleAiScoreboard() {
  const [stats, setStats] = useState<PleAiStats | null>(null);
  const [loading, setLoading] = useState(true);
  const [ui, setUi] = useState<AiScoreboardUi>(initialUi);
  const [predictions, setPredictions] = useState<PredictionCache>({});

  const patchUi = (patch: Partial<AiScoreboardUi>) => setUi((prev) => ({ ...prev, ...patch }));

  const confidence = useMemo(
    () => (stats?.recent.length ? splitByConfidence(stats.recent) : null),
    [stats],
  );

  const pleGroups = useMemo(
    () => (stats?.recent.length ? groupRecordsByPle(stats.recent) : []),
    [stats],
  );

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      setLoading(true);
      const data = await fetchPleAiStats();
      if (!cancelled) {
        setStats(data);
        setLoading(false);
      }
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  const toggleSection = () => {
    patchUi({
      sectionOpen: !ui.sectionOpen,
      expandedSlug: ui.sectionOpen ? null : ui.expandedSlug,
    });
  };

  const togglePle = (slug: string) => {
    const opening = ui.expandedSlug !== slug;
    patchUi({ expandedSlug: opening ? slug : null });
    if (opening) void loadPredictions(slug);
  };

  /** 머리의 대회 칩 — 섹션을 열고 그 대회까지 바로 펼친다. */
  const openPle = (slug: string) => {
    patchUi({ sectionOpen: true, expandedSlug: slug });
    void loadPredictions(slug);
  };

  /** 펼칠 때 한 번만 받는다. 실패해도 목록 자체는 그대로 보인다. */
  const loadPredictions = async (slug: string) => {
    if (predictions[slug]) return;
    setPredictions((prev) => ({ ...prev, [slug]: { status: "loading" } }));
    const result = await fetchAiPredictions(slug);
    setPredictions((prev) => ({ ...prev, [slug]: result }));
  };

  return (
    <section id="ai-record" className="mx-auto w-full max-w-6xl scroll-mt-24 px-4">
      <div className="border-t-2 border-foreground">
        <div className="flex flex-col gap-4 pt-3 pb-4 sm:flex-row sm:items-end sm:justify-between">
          <div className="min-w-0">
            <h2 className="font-sport text-2xl leading-none text-foreground sm:text-3xl">
              AI 승패 예측 기록
            </h2>
            <p className="mt-1 text-sm text-muted-foreground">
              서사·오즈·루머 분석을 합쳐 예측 · 경기 결과 확정 시 자동 채점
            </p>
          </div>
          {/* 전체 적중률은 바로 위 KPI 타일이 이미 크게 세운다 — 같은 숫자를 두 번 세우지
              않고, 여기서는 **대회별로 나눈 성적**을 접힌 상태에서도 보여 준다(2026-12-28).
              칩을 누르면 그 대회의 경기별 기록이 바로 펼쳐진다. */}
          {stats && stats.totalGraded > 0 && (
            <div className="flex min-w-0 flex-col gap-2 sm:items-end">
              {pleGroups.length > 0 && (
                <ul className="flex flex-wrap gap-2 sm:justify-end">
                  {pleGroups.map((group) => (
                    <li key={group.slug}>
                      <button
                        type="button"
                        onClick={() => openPle(group.slug)}
                        className={cn(
                          "flex flex-col rounded-lg border px-3 py-1.5 text-left transition-colors hover:bg-card-2",
                          ui.sectionOpen && ui.expandedSlug === group.slug
                            ? "border-data/40"
                            : "border-border",
                        )}
                      >
                        <span className="text-xs text-muted-foreground">{group.label}</span>
                        <span className="text-sm font-bold tabular-nums text-foreground">
                          {group.correct}/{group.total}
                          <span className="ml-1 text-xs font-medium text-muted-foreground">
                            적중
                          </span>
                        </span>
                      </button>
                    </li>
                  ))}
                </ul>
              )}
              {!loading && pleGroups.length > 0 && (
                <button
                  type="button"
                  onClick={toggleSection}
                  className="inline-flex w-fit items-center gap-1.5 rounded-lg border border-border px-3 py-1.5 text-sm font-medium text-foreground transition-colors hover:bg-card-2"
                  aria-expanded={ui.sectionOpen}
                >
                  {ui.sectionOpen ? "접기" : "경기별 기록 보기"}
                  <ChevronDown
                    className={cn("size-4 transition-transform", ui.sectionOpen && "rotate-180")}
                    aria-hidden
                  />
                </button>
              )}
            </div>
          )}
        </div>

        {/* 확신도 대비 적중 — 숫자를 지어내지 않고 분모를 같이 쓴다(DESIGN §14). 표본이 작아
            「경향」 이상으로 읽히지 않게 표본 수와 다인전 주의를 바로 옆에 둔다. */}
        {!loading && confidence && (
          <div className="flex flex-wrap items-baseline gap-x-6 gap-y-1 border-t border-border py-3 text-sm">
            <span className="font-semibold text-foreground">자신 있던 경기를 더 맞혔나</span>
            <span className="text-muted-foreground">
              AI 승률 {Math.round(CONFIDENT_AT * 100)}% 이상{" "}
              <b className="font-bold text-data tabular-nums">
                {confidence.high.hit}/{confidence.high.n}
              </b>{" "}
              적중
            </span>
            <span className="text-muted-foreground">
              {Math.round(CONFIDENT_AT * 100)}% 미만{" "}
              <b className="font-bold text-foreground tabular-nums">
                {confidence.low.hit}/{confidence.low.n}
              </b>{" "}
              적중
            </span>
            <span className="text-xs text-muted-foreground">
              표본 {confidence.high.n + confidence.low.n}경기 · 다인전은 선택지가 많아 승률이 낮게
              나온다
            </span>
          </div>
        )}

        {loading && (
          <p className="border-t border-border py-6 text-center text-sm text-stone-500">
            기록 불러오는 중…
          </p>
        )}

        {!loading && (!stats || stats.totalGraded === 0) && (
          <p className="border-t border-border py-6 text-center text-sm text-stone-500">
            아직 채점된 AI 예측이 없습니다. PLE 페이지에서 카드를 동기화하고 결과를 등록하면 기록이
            쌓입니다.
          </p>
        )}

        {!loading && ui.sectionOpen && pleGroups.length > 0 && (
          <div className="border-t border-border pb-4 pt-2">
            <ul className="space-y-1">
              {pleGroups.map((group) => {
                const isOpen = ui.expandedSlug === group.slug;
                const accuracy =
                  group.total > 0 ? Math.round((group.correct / group.total) * 100) : 0;
                return (
                  <li
                    key={group.slug}
                    className="overflow-hidden rounded-xl border border-border bg-card"
                  >
                    <button
                      type="button"
                      onClick={() => togglePle(group.slug)}
                      className="flex w-full items-center justify-between gap-3 px-4 py-3 text-left transition-colors hover:bg-card-2"
                      aria-expanded={isOpen}
                    >
                      <span className="font-semibold text-stone-800 dark:text-stone-100">
                        {group.label}
                      </span>
                      <span className="flex shrink-0 items-center gap-2 text-sm text-muted-foreground">
                        <span className="tabular-nums">
                          {group.correct}/{group.total}
                          <span className="mx-1 text-stone-600">·</span>
                          {accuracy}%
                        </span>
                        <ChevronDown
                          className={cn(
                            "size-4 text-stone-500 transition-transform",
                            isOpen && "rotate-180",
                          )}
                          aria-hidden
                        />
                      </span>
                    </button>
                    {isOpen && (
                      <div className="border-t border-border px-3 py-3">
                        <ul className="space-y-1.5">
                          {group.rows.map((row) => (
                            <AiMatchRow
                              key={`${row.eventSlug}-${row.matchKey}`}
                              row={row}
                              prediction={pickPrediction(predictions[group.slug], row.matchKey)}
                            />
                          ))}
                        </ul>
                        <GroupFooter entry={predictions[group.slug]} />
                      </div>
                    )}
                  </li>
                );
              })}
            </ul>
          </div>
        )}
      </div>
    </section>
  );
}
