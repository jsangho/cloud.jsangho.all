"use client";

import { useEffect, useMemo, useState } from "react";
import Link from "next/link";
import { Loader2 } from "lucide-react";
import { useAuth } from "@/context/auth-context";
import { cn } from "@/lib/utils";
import { PageHeader } from "@/components/page-header";
import { SectionHeading } from "@/components/section-heading";
import { WweArenaShell } from "@/components/wwe-arena-shell";
import {
  nicknameColorClass,
  RankingBadgeTag,
  RankingTitleTag,
} from "@/components/ranking-cosmetics";
import {
  fetchRankings,
  formatAccuracy,
  formatAccuracySample,
  type RankingRow,
} from "@/lib/rankings-api";

/** 순위표가 한 번에 받는 행 수 — 이보다 적게 오면 그게 전체 참가자 수다. */
const RANKINGS_LIMIT = 20;

type RankingsPageState = {
  loading: boolean;
  unavailable: boolean;
  rows: RankingRow[];
  myRank: RankingRow | null;
};

const initialState: RankingsPageState = {
  loading: true,
  unavailable: false,
  rows: [],
  myRank: null,
};

function rankRowClass(rank: number, isMe: boolean) {
  const base = "border-b border-stone-200/35 dark:border-stone-800/35";

  if (rank === 1) {
    return cn(base, "rankings-row-first", isMe && "ring-1 ring-inset ring-brand-400/20");
  }
  if (rank === 2 || rank === 3) {
    return cn(
      base,
      "bg-stone-900/15",
      isMe && "bg-brand-500/[0.04] ring-1 ring-inset ring-brand-500/15",
    );
  }
  return cn(base, isMe && "bg-brand-500/[0.04] ring-1 ring-inset ring-brand-500/15");
}

function rankNumberClass(rank: number) {
  const base = "text-sm tabular-nums";
  if (rank === 1) return cn(base, "font-black text-brand-600 dark:text-brand-300/90");
  if (rank <= 3) return cn(base, "font-bold text-stone-600 dark:text-stone-300");
  return cn(base, "font-semibold text-stone-500");
}

function rankTextClass(rank: number) {
  if (rank === 1) return "text-stone-900 dark:text-white";
  if (rank <= 3) return "text-stone-700 dark:text-stone-200";
  return "text-stone-600 dark:text-stone-300";
}

function TableRow({ row, isMe }: { row: RankingRow; isMe: boolean }) {
  const text = rankTextClass(row.rank);
  const sample = formatAccuracySample(row);

  return (
    <tr className={rankRowClass(row.rank, isMe)}>
      <td className={cn("py-3.5 pr-3 text-right", rankNumberClass(row.rank))}>{row.rank}</td>
      <td className={cn("py-3.5 pr-3", text)}>
        <RankingTitleTag item={row.title} />
        <span
          className={cn(
            "text-sm",
            row.rank === 1 ? "font-bold text-head-of-table" : "font-medium",
            // 구매한 닉네임 색상은 순위별 기본 색을 덮는다.
            nicknameColorClass(row.nicknameColor),
          )}
        >
          {row.nickname}
        </span>
        <RankingBadgeTag item={row.badge} className="ml-1.5" />
        {isMe && (
          <span className="ml-2 rounded-md border border-brand-500/25 bg-brand-100 dark:bg-brand-950/30 px-1.5 py-0.5 text-xs font-bold tracking-wide text-brand-700 dark:text-brand-200/90">
            나
          </span>
        )}
      </td>
      <td className={cn("py-3.5 pr-3 text-right text-sm font-medium tabular-nums", text)}>
        {row.score}
      </td>
      <td className={cn("py-3.5 text-right text-sm font-medium tabular-nums", text)}>
        {formatAccuracy(row.accuracy)}
        {/* **분모를 함께 적는다** — 12경기 67%와 3경기 67%가 같아 보이면 안 된다
            (DESIGN.md §14). 서버가 아직 안 주면 백분율만 남는다. */}
        {sample && (
          <span className="block text-xs font-normal text-muted-foreground sm:ml-1.5 sm:inline">
            {sample}
          </span>
        )}
      </td>
    </tr>
  );
}

function RankingsTable({ rows, userNickname }: { rows: RankingRow[]; userNickname?: string }) {
  return (
    <div className="overflow-x-auto">
      {/* 좁은 화면에서는 최소 폭을 풀어 네 칸이 한 화면에 들어오게 한다 — 예전에는
          520px 고정이라 390px에서 점수·성공 확률이 가로 스크롤 밖에 있었다. */}
      <table className="w-full sm:min-w-[520px]">
        <thead>
          <tr className="border-b border-stone-200/50 dark:border-stone-700/50">
            <th className="py-3 pr-3 text-right text-xs font-bold uppercase tracking-wider text-stone-500">
              순위
            </th>
            <th className="py-3 pr-3 text-left text-xs font-bold uppercase tracking-wider text-stone-500">
              닉네임
            </th>
            <th className="py-3 pr-3 text-right text-xs font-bold uppercase tracking-wider text-stone-500">
              점수
            </th>
            <th className="py-3 text-right text-xs font-bold uppercase tracking-wider text-stone-500">
              성공 확률
            </th>
          </tr>
        </thead>
        <tbody>
          {rows.map((row) => (
            <TableRow
              key={`${row.rank}-${row.nickname}`}
              row={row}
              isMe={!!userNickname && row.nickname === userNickname}
            />
          ))}
        </tbody>
      </table>
    </div>
  );
}

export default function RankingsPage() {
  const { user, isReady } = useAuth();
  const [state, setState] = useState<RankingsPageState>(initialState);

  useEffect(() => {
    if (!isReady) return;

    let cancelled = false;
    setState((prev) => ({ ...prev, loading: true, unavailable: false }));

    void (async () => {
      const data = await fetchRankings({
        limit: RANKINGS_LIMIT,
        nickname: user?.nickname,
      });
      if (cancelled) return;
      setState({
        loading: false,
        unavailable: data === null,
        rows: data?.rows ?? [],
        myRank: data?.myRank ?? null,
      });
    })();

    return () => {
      cancelled = true;
    };
  }, [isReady, user?.nickname, user?.id]);

  const myRow = useMemo(() => {
    if (!user) return null;
    const inTop = state.rows.find((r) => r.nickname === user.nickname);
    return inTop ?? state.myRank;
  }, [state.rows, state.myRank, user]);

  const showMySection =
    !!user && myRow != null && !state.rows.some((r) => r.nickname === user.nickname);

  return (
    <WweArenaShell>
      <div className="mx-auto w-full max-w-6xl px-4 py-8 sm:py-10">
        <PageHeader
          title="순위표"
          description="닉네임 · 점수 · 예측 성공 확률(%) 기준으로 표시합니다. 로그인 후 예측한 회원만 집계됩니다."
          className="mb-10"
        />

        {!isReady || state.loading ? (
          <div className="flex items-center justify-center gap-2 py-16 text-sm text-muted-foreground">
            <Loader2 className="h-4 w-4 animate-spin text-brand-400/80" />
            불러오는 중…
          </div>
        ) : state.unavailable ? (
          <div className="border-y border-border py-8 text-center text-sm text-muted-foreground">
            순위를 불러오지 못했습니다. 백엔드가 실행 중인지 확인해 주세요.
          </div>
        ) : (
          /*
           * **카드 한 장으로 묶는다** (2026-12-28). 표 아래에 「내 순위」가 별도 카드로
           * 서 있어서, 참가자가 한 명뿐인 지금은 짧은 카드 둘 + 큰 빈 공간이 고장 난
           * 페이지처럼 읽혔다. 표 · 참가자 수 · 내 순위 · 다음 행동을 한 카드에 세운다.
           * 행이나 숫자를 채워 넣지 않는다 — 몇 명인지를 그대로 적는다.
           */
          // 상자 없이 잉크 선으로 연다 — 모든 화면의 구역 문법이다(2026-12-28 통일).
          <section aria-labelledby="rankings-top" className="lg:max-w-3xl">
            <SectionHeading
              id="rankings-top"
              title="TOP 20"
              className="mb-4"
              // 20명을 못 채웠으면 응답 행 수가 곧 전체 참가자 수다.
              note={
                state.rows.length > 0 && state.rows.length < RANKINGS_LIMIT
                  ? `아직 순위에 오른 참가자가 ${state.rows.length}명입니다.`
                  : undefined
              }
            />

            {state.rows.length === 0 ? (
              <p className="py-8 text-center text-sm text-muted-foreground">
                아직 순위에 올라온 유저가 없습니다. PLE에서 예측하고 결과가 확정되면 표시됩니다.
              </p>
            ) : (
              <RankingsTable rows={state.rows} userNickname={user?.nickname} />
            )}

            {/* 내 순위 — 표에 이미 있으면 따로 세우지 않는다. */}
            {showMySection && myRow && (
              <div className="mt-4">
                <h2 className="mb-1 text-xs font-semibold text-muted-foreground">내 순위</h2>
                <RankingsTable rows={[myRow]} userNickname={user?.nickname} />
              </div>
            )}

            <div className="mt-5 flex flex-col gap-3 border-t border-border pt-4 sm:flex-row sm:items-center sm:justify-between">
              <p className="text-sm text-muted-foreground">
                {!user ? (
                  <>
                    <Link
                      href="/login"
                      className="font-semibold text-brand-link underline-offset-4 hover:underline"
                    >
                      로그인
                    </Link>
                    하면 내 순위가 여기에 표시됩니다.
                  </>
                ) : myRow == null ? (
                  "아직 채점된 예측이 없습니다. 예측한 경기의 결과가 나오면 순위에 반영됩니다."
                ) : showMySection ? (
                  "예측한 경기의 결과가 나올 때마다 순위가 다시 계산됩니다."
                ) : (
                  "TOP 20 표에 내 순위가 포함되어 있습니다."
                )}
              </p>
              {/*
               * 골드 풀 pill은 예측 「제출」·회원가입 몫이다 (DESIGN.md §4). 이 링크는
               * 제출이 아니라 PLE 페이지로 **가는** 내비라 보조 pill로 둔다 — 순위표의
               * 골드(1위 행)와도 겹치지 않는다.
               */}
              <Link
                href="/ple"
                className="inline-flex h-8 shrink-0 items-center justify-center self-start rounded-full border border-border bg-card px-4 text-sm font-semibold text-foreground transition-colors hover:bg-card-2 sm:self-auto"
              >
                예측하러 가기 →
              </Link>
            </div>
          </section>
        )}
      </div>
    </WweArenaShell>
  );
}
