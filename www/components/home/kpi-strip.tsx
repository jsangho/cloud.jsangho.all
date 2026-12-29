"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { ArrowUpRight } from "lucide-react";
import { fetchKayfabeKpi, type KayfabeKpi } from "@/lib/ple-events-api";
import { fetchPleAiStats, type PleAiStats } from "@/lib/ple-ai-stats";
import { cn } from "@/lib/utils";

/**
 * 홈 KPI 스트립 — **실제 수치만 세운다** (KAYFABE 2.0 §7·§12).
 *
 * 값은 이미 있던 두 엔드포인트에서 온다: `/ple_events/events`(대회·경기 수) ·
 * `/ple-matches/competitors`(선수 수) · `/ple_events/ai-stats`(AI 표본·적중).
 *
 * **작아도 그대로 쓴다.** 열한 대회, 예순여덟 경기가 지금 이 서비스가 가진 전부이고,
 * 포트폴리오에서 중요한 것은 숫자의 크기가 아니라 그게 진짜인지다. 못 받은 값은
 * 타일을 아예 안 그린다 — 0이나 임시값으로 채우면 그 순간 거짓이 된다.
 */
type KpiTile = {
  value: string;
  /** 한국어 라벨 — 영문 대문자 한 줄로는 무엇을 센 숫자인지가 안 읽혔다(2026-12-28). */
  label: string;
  /** 값 아래 한 줄 — 분모나 단서. 없으면 안 그린다. */
  note?: string;
  /** 타일을 누르면 그 숫자가 사는 화면으로 간다. */
  href: string;
  tone?: "default" | "data";
  /** 0~1 비율 하나 — 있으면 가로 미터 바를 그린다(DESIGN.md §16). */
  meter?: number;
};

/**
 * 상자 네 개가 아니라 **점수판 한 줄**이다 (2026-12-28 slop-audit LAYOUT-05).
 * 칸 사이 머리카락 선은 `gap-px` 사이로 비치는 경계색이고, 위아래만 선을 긋는다.
 */
const SCOREBOARD = "grid grid-cols-2 gap-px border-y border-border bg-border lg:grid-cols-4";

type TileProps = {
  tile: KpiTile;
};

function Tile({ tile }: TileProps) {
  return (
    <Link
      href={tile.href}
      className="group flex flex-col bg-background px-4 py-4 transition-colors hover:bg-surface-2 sm:px-5"
    >
      <span className="flex items-center justify-between gap-2 text-sm font-medium text-muted-foreground">
        {tile.label}
        <ArrowUpRight
          className="size-3.5 shrink-0 opacity-0 transition-opacity group-hover:opacity-100 group-focus-visible:opacity-100"
          aria-hidden
        />
      </span>
      <span
        className={cn(
          "mt-1 whitespace-nowrap text-2xl font-bold tabular-nums sm:text-4xl",
          tile.tone === "data" ? "text-data" : "text-foreground",
        )}
      >
        {tile.value}
      </span>
      {tile.meter != null && (
        <span
          className="mt-2 block h-1.5 w-full overflow-hidden rounded-full bg-surface-2"
          aria-hidden
        >
          <span
            className="block h-full rounded-full bg-data"
            style={{ width: `${Math.round(Math.min(1, Math.max(0, tile.meter)) * 100)}%` }}
          />
        </span>
      )}
      {tile.note && <span className="mt-1.5 text-xs text-muted-foreground">{tile.note}</span>}
    </Link>
  );
}

export function KpiStrip({ className }: { className?: string }) {
  const [kpi, setKpi] = useState<KayfabeKpi | null>(null);
  const [ai, setAi] = useState<PleAiStats | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      const [counts, stats] = await Promise.all([fetchKayfabeKpi(), fetchPleAiStats()]);
      if (cancelled) return;
      setKpi(counts);
      setAi(stats);
      setLoading(false);
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  if (loading) {
    return (
      <div className={cn(SCOREBOARD, className)} aria-hidden>
        {[0, 1, 2, 3].map((i) => (
          <div key={i} className="h-[7.5rem] animate-pulse bg-background" />
        ))}
      </div>
    );
  }

  const tiles: KpiTile[] = [];
  // 단서는 서버 `status`로만 센다. 「예정 N」은 쓰지 않는다 — 목록에는 올해 열리지 않아
  // 감춘 대회도 `upcoming`으로 남아 있어, 그 수를 세면 열리지 않을 대회까지 예정이 된다.
  if (kpi) {
    tiles.push({
      value: String(kpi.events),
      label: "PLE 대회",
      note: `결과 확정 ${kpi.finishedEvents}개 대회`,
      href: "/ple",
    });
    tiles.push({
      value: String(kpi.matches),
      label: "기록된 경기",
      note: `끝난 대회의 경기 ${kpi.finishedMatches}건`,
      href: "/results",
    });
    if (kpi.wrestlers != null) {
      tiles.push({
        value: String(kpi.wrestlers),
        label: "선수 명부",
        note: "선수별 전적·타이틀·출신 기록",
        href: "/data-center/wrestlers",
      });
    }
  }
  // **표본이 없으면 AI 타일 자체가 없다** (DESIGN.md §14). 0%로 그리면
  // "틀렸다"로 읽히고, 숨기면 "아직 잴 것이 없다"로 읽힌다 — 후자가 사실이다.
  //
  // **적중률 하나만 크게 세우지 않는다** (2026-08-20 사용자 결정) — 분자/분모를
  // **같은 타일 안에 같은 크기로** 세운다. 예전에는 표본·적중·적중률을 타일 셋으로
  // 나눴는데, 바로 아래 AI 스코어보드가 같은 숫자를 다시 보여 줘서 홈에 같은 값이
  // 두 번 섰다(2026-12-28). 한 타일로 합쳐도 "무엇의 70%인가"는 그대로 읽힌다.
  if (ai && ai.totalGraded > 0) {
    tiles.push({
      value:
        ai.accuracyPercent != null
          ? `${ai.accuracyPercent}% · ${ai.correct}/${ai.totalGraded}`
          : `${ai.correct}/${ai.totalGraded}`,
      label: "AI 예측 적중률",
      note: `채점된 ${ai.totalGraded}경기 · 빗나감 ${ai.incorrect}건`,
      href: "#ai-record",
      tone: "data",
      meter: ai.correct / ai.totalGraded,
    });
  }

  if (tiles.length === 0) return null;

  return (
    <div className={cn(SCOREBOARD, className)}>
      {tiles.map((tile) => (
        <Tile key={tile.label} tile={tile} />
      ))}
    </div>
  );
}
