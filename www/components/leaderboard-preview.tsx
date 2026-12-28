"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { Bot, Loader2 } from "lucide-react";
import { SectionHeading } from "@/components/home/section-heading";
import { useAuth } from "@/context/auth-context";
import { cn } from "@/lib/utils";
import { fetchPleAiStats, type PleAiStats } from "@/lib/ple-ai-stats";
import {
  fetchRankings,
  formatAccuracy,
  formatAccuracySample,
  type RankingRow,
} from "@/lib/rankings-api";
import {
  nicknameColorClass,
  RankingBadgeTag,
  RankingTitleTag,
} from "@/components/ranking-cosmetics";

type PreviewState = {
  loading: boolean;
  unavailable: boolean;
  rows: RankingRow[];
  /** 로그인한 사람이 TOP 5 밖일 때만 쓴다 — 서버가 `myRank`로 준다. */
  myRank: RankingRow | null;
  /** 기준선으로 세우는 AI 성적. 못 받으면 그 줄을 안 그린다. */
  ai: PleAiStats | null;
};

const initialState: PreviewState = {
  loading: true,
  unavailable: false,
  rows: [],
  myRank: null,
  ai: null,
};

const ROW_GRID = "grid grid-cols-[1.5rem_minmax(0,1fr)_5.5rem_3rem] items-center gap-2";

function rankNumberClass(rank: number) {
  if (rank === 1) return "font-black text-brand-600 dark:text-brand-300/90";
  if (rank <= 3) return "font-bold text-foreground";
  return "font-semibold text-muted-foreground";
}

type RankRowProps = {
  row: RankingRow;
  isMe: boolean;
};

function RankRow({ row, isMe }: RankRowProps) {
  const sample = formatAccuracySample(row);
  return (
    <li
      className={cn(
        ROW_GRID,
        "border-b border-border px-1 py-2.5",
        isMe && "bg-brand-50 dark:bg-brand-950/40",
      )}
    >
      <span className={cn("text-right text-sm tabular-nums", rankNumberClass(row.rank))}>
        {row.rank}
      </span>
      <span className="flex min-w-0 items-center gap-1.5">
        <RankingTitleTag item={row.title} />
        <span
          className={cn(
            "truncate text-sm font-medium text-foreground",
            nicknameColorClass(row.nicknameColor),
          )}
        >
          {row.nickname}
        </span>
        <RankingBadgeTag item={row.badge} />
        {isMe && <span className="shrink-0 text-xs font-semibold text-brand-link">나</span>}
      </span>
      <span className="text-right text-xs tabular-nums text-muted-foreground">
        <span className="text-sm font-semibold text-foreground">
          {formatAccuracy(row.accuracy)}
        </span>
        {sample && <span className="block">{sample}</span>}
      </span>
      <span className="text-right text-sm font-bold tabular-nums text-foreground">{row.score}</span>
    </li>
  );
}

/**
 * 홈 순위표 미리보기.
 *
 * 참가자가 적어 다섯 칸 중 대부분이 비던 카드다(2026-12-28 「허전하다」). 빈 칸을
 * 상자로 세우지 않고, 이미 오는 데이터로 채운다:
 * - 행마다 **적중률과 분모**(`correct/graded`) — 점수만으로는 무엇을 잘했는지가 안 읽혔다.
 * - **AI 기준선** 한 줄 — 홈 KPI·스코어보드와 같은 `/ai-stats` 요청을 나눠 쓴다
 *   (`shareInFlight`). 블루는 데이터 자리라 이 줄에만 선다(§2).
 * - 로그인한 사람이 TOP 5 밖이면 서버의 `myRank` 한 줄.
 */
export function LeaderboardPreview({ className }: { className?: string }) {
  const { user, isReady } = useAuth();
  const [state, setState] = useState<PreviewState>(initialState);

  useEffect(() => {
    if (!isReady) return;

    let cancelled = false;
    void (async () => {
      const [data, ai] = await Promise.all([
        fetchRankings({ limit: 5, nickname: user?.nickname }),
        fetchPleAiStats(),
      ]);
      if (cancelled) return;
      setState({
        loading: false,
        unavailable: data === null,
        rows: data?.rows ?? [],
        myRank: data?.myRank ?? null,
        ai,
      });
    })();

    return () => {
      cancelled = true;
    };
  }, [isReady, user?.nickname]);

  const { loading, unavailable, rows, myRank, ai } = state;
  const showMyRank = myRank != null && !rows.some((row) => row.nickname === myRank.nickname);
  const showAi = ai != null && ai.totalGraded > 0;

  return (
    <section className={cn("flex flex-col", className)} aria-labelledby="home-rank-title">
      <SectionHeading
        id="home-rank-title"
        title="예측 순위 TOP 5"
        note="적중률 옆 숫자는 채점된 경기 수"
        className="mb-3"
        action={
          <Link
            href="/rankings"
            className="shrink-0 text-sm font-semibold text-brand-800 hover:underline dark:text-brand-300"
          >
            전체 순위
          </Link>
        }
      />

      {!isReady || loading ? (
        <div className="flex items-center justify-center gap-2 py-8 text-sm text-muted-foreground">
          <Loader2 className="h-4 w-4 animate-spin text-brand-400/80" />
          불러오는 중…
        </div>
      ) : unavailable ? (
        <p className="py-8 text-center text-sm text-muted-foreground">
          순위를 불러오지 못했습니다.
        </p>
      ) : (
        <>
          <div
            className={cn(
              ROW_GRID,
              "border-b border-border px-1 pb-1.5 text-xs text-muted-foreground",
            )}
            aria-hidden
          >
            <span className="text-right">#</span>
            <span>닉네임</span>
            <span className="text-right">적중률</span>
            <span className="text-right">점수</span>
          </div>

          {rows.length === 0 ? (
            <p className="border-b border-border px-1 py-4 text-center text-sm text-muted-foreground">
              아직 순위에 올라온 유저가 없습니다.
            </p>
          ) : (
            <ul>
              {rows.map((row) => (
                <RankRow
                  key={`${row.rank}-${row.nickname}`}
                  row={row}
                  isMe={row.nickname === user?.nickname}
                />
              ))}
              {showMyRank && <RankRow row={myRank} isMe />}
            </ul>
          )}

          {/* 서버는 닉네임을 받아야 `myRank`를 준다 — 로그인 전에는 그 줄이 없다는 것을 적는다. */}
          {!user && rows.length > 0 && (
            <p className="mt-1.5 px-1 text-xs text-muted-foreground">
              로그인하면 TOP 5 밖이어도 내 순위가 이 아래에 함께 표시됩니다.
            </p>
          )}

          {/* AI는 순위에 들지 않는다 — 점수 칸을 비우고 「비교 기준」으로만 세운다.
              채점된 경기 묶음이 사람마다 달라서 분모를 같이 적는다(§14). */}
          {showAi && (
            <div className={cn(ROW_GRID, "mt-3 rounded-lg bg-data-surface px-1 py-2.5")}>
              <Bot className="ml-auto size-4 text-data" aria-hidden />
              <span className="min-w-0 truncate text-sm font-medium text-foreground">
                KAYFABE AI <span className="text-xs text-muted-foreground">· 비교 기준</span>
              </span>
              <span className="text-right text-xs tabular-nums text-muted-foreground">
                <span className="text-sm font-semibold text-data">
                  {ai.accuracyPercent != null ? `${ai.accuracyPercent}%` : "—"}
                </span>
                <span className="block">
                  {ai.correct}/{ai.totalGraded} 경기
                </span>
              </span>
              <span className="text-right text-xs text-muted-foreground">—</span>
            </div>
          )}

          {/* 참가자가 적을 때 표가 덜 차 보이는 것을 숨기지 않고 사실대로 적는다.
              숫자를 채워 넣지 않고, 순위에 오르는 길(예측 참여)만 알려 준다. */}
          {rows.length < 3 && (
            <div className="mt-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <p className="text-sm text-muted-foreground">
                  {rows.length === 0
                    ? "첫 예측을 남기면 이 자리에 오릅니다."
                    : `아직 참가자가 ${rows.length}명입니다. 예측에 참여하면 순위에 오릅니다.`}
                </p>
                <Link
                  href="/ple"
                  className="inline-flex h-8 items-center rounded-full border border-border px-4 text-xs font-semibold text-foreground transition-colors hover:bg-surface-2"
                >
                  예측하러 가기
                </Link>
              </div>
            </div>
          )}
        </>
      )}
    </section>
  );
}
