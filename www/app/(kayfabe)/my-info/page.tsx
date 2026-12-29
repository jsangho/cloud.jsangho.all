"use client";

import { PageHeader } from "@/components/page-header";
import { SectionHeading } from "@/components/section-heading";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { useEffect, useState } from "react";
import { Button } from "@/components/ui/button";
import { useAuth } from "@/context/auth-context";
import {
  clamp01,
  fetchRankings,
  formatAccuracy,
  formatAccuracySample,
  type RankingRow,
} from "@/lib/rankings-api";

type MyInfoPageState = {
  statsLoading: boolean;
  stats: RankingRow | null;
  statsUnavailable: boolean;
};

const initialStatsState: MyInfoPageState = {
  statsLoading: true,
  stats: null,
  statsUnavailable: false,
};

const OAUTH_PROVIDER_LABELS: Record<string, string> = {
  naver: "네이버",
  kakao: "카카오",
  google: "구글",
};

function oauthProviderLabel(provider: string | undefined): string {
  if (!provider) return "이메일";
  return OAUTH_PROVIDER_LABELS[provider] ?? provider;
}

export default function MyInfoPage() {
  const router = useRouter();
  const { user, isReady } = useAuth();
  const [statsState, setStatsState] = useState<MyInfoPageState>(initialStatsState);

  useEffect(() => {
    if (isReady && !user) {
      router.replace("/login");
    }
  }, [isReady, user, router]);

  useEffect(() => {
    if (!user) return;

    let cancelled = false;
    setStatsState((prev) => ({
      ...prev,
      statsLoading: true,
      statsUnavailable: false,
    }));

    void (async () => {
      try {
        const data = await fetchRankings({ nickname: user.nickname, limit: 1 });
        if (cancelled) return;
        const mine = data?.myRank ?? null;
        setStatsState({
          statsLoading: false,
          stats: mine,
          statsUnavailable: data === null,
        });
      } catch {
        if (cancelled) return;
        setStatsState({
          statsLoading: false,
          stats: null,
          statsUnavailable: true,
        });
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [user?.nickname, user?.id]);

  if (!isReady || !user) {
    return (
      <main className="mx-auto max-w-lg px-4 py-16 text-center text-muted-foreground">
        불러오는 중...
      </main>
    );
  }

  const { statsLoading, stats, statsUnavailable } = statsState;

  return (
    <main className="mx-auto w-full max-w-6xl px-4 py-8 sm:py-10">
      <div className="max-w-2xl">
        <PageHeader title="내 정보" className="mb-6" />
        <dl className="divide-y divide-border border-y border-border text-sm">
          <InfoRow label="닉네임" value={user.nickname} />
          <InfoRow label="이메일" value={user.email ?? "미제공"} />
          <InfoRow label="역할" value={user.role} />
          <InfoRow label="로그인 방식" value={oauthProviderLabel(user.oauthProvider)} />
        </dl>

        <section className="mt-12" aria-labelledby="my-ple-stats">
          <SectionHeading
            id="my-ple-stats"
            title="PLE 승부예측"
            note="결과가 확정된 경기만 점수·성공률에 반영됩니다."
          />
          {statsLoading ? (
            <div className="mt-4 grid grid-cols-3 gap-2 sm:gap-3" aria-hidden>
              {[0, 1, 2].map((i) => (
                <div key={i} className="h-[5.5rem] animate-pulse rounded-lg bg-surface-2" />
              ))}
            </div>
          ) : statsUnavailable ? (
            <p className="mt-4 text-sm text-muted-foreground">
              순위 정보를 불러오지 못했습니다. 잠시 후 다시 확인해 주세요.
            </p>
          ) : stats ? (
            <>
              <div className="mt-4 grid grid-cols-3 gap-2 sm:gap-3">
                <StatTile label="순위" value={`${stats.rank}위`} accent />
                <StatTile
                  label="적중률"
                  value={formatAccuracy(stats.accuracy)}
                  note={formatAccuracySample(stats)}
                  meter={stats.accuracy}
                />
                <StatTile label="적중 배점" value={`${stats.score.toLocaleString("ko-KR")} P`} />
              </div>
              {/* 내비의 P(상점 잔액)와 숫자가 다른 이유를 화면에서 설명한다 —
                  잔액은 적중 배점에 지급·환급을 더하고 지출을 뺀 값이다. */}
              <p className="mt-3 text-xs text-muted-foreground">
                상단 내비의 P는 상점에서 쓰는 잔액입니다. 적중 배점에 지급·환급을 더하고 지출을 뺀
                값이라 위 숫자와 다릅니다.
              </p>
            </>
          ) : (
            <p className="mt-4 text-sm text-muted-foreground">
              아직 채점된 예측이 없습니다. PLE 페이지에서 예측하고 결과가 나오면 점수가 쌓입니다.
            </p>
          )}
        </section>

        <div className="mt-8 flex flex-col gap-2 sm:flex-row">
          <Button variant="outline" asChild className="flex-1 rounded-full">
            <Link href="/rankings">순위표 보기</Link>
          </Button>
          <Button variant="outline" asChild className="flex-1 rounded-full">
            <Link href="/">홈으로 돌아가기</Link>
          </Button>
        </div>
      </div>
    </main>
  );
}

function InfoRow({ label, value }: { label: string; value: string }) {
  return (
    <div className="flex items-baseline justify-between gap-4 py-3">
      <dt className="text-muted-foreground">{label}</dt>
      <dd className="font-medium text-foreground">{value}</dd>
    </div>
  );
}

/**
 * 예측 성적 KPI 타일 — 숫자가 먼저, 라벨이 그 아래 (DESIGN.md §16).
 *
 * 타일 모양·타입 스케일은 홈의 `components/home/kpi-strip.tsx`를 따른다.
 * 골드(`accent`)는 **순위 하나에만** 쓴다 — 여러 칸에 퍼뜨리면 "랭킹·성취"라는
 * 뜻이 희석된다 (DESIGN.md §7).
 */
function StatTile({
  label,
  value,
  note,
  meter,
  accent,
}: {
  label: string;
  value: string;
  note?: string | null;
  /** 0~1. 주면 값 아래 가로 미터 바를 그린다 — 비율 하나의 기본 형태다 (§16). */
  meter?: number;
  accent?: boolean;
}) {
  return (
    <div className="flex flex-col justify-start border-t border-border pt-3">
      <p
        className={
          accent
            ? "text-2xl font-bold tabular-nums text-brand-600 dark:text-brand-300/90 sm:text-3xl"
            : "text-2xl font-bold tabular-nums text-foreground sm:text-3xl"
        }
      >
        {value}
      </p>
      <p className="mt-1 text-xs font-medium text-muted-foreground">{label}</p>
      {meter != null && (
        <div className="mt-2 h-1.5 w-full overflow-hidden rounded-sm bg-surface-2" aria-hidden>
          <div
            className="h-full rounded-sm bg-chart-win"
            style={{ width: `${Math.round(clamp01(meter) * 100)}%` }}
          />
        </div>
      )}
      {note && <p className="mt-1 text-xs text-muted-foreground">{note}</p>}
    </div>
  );
}
