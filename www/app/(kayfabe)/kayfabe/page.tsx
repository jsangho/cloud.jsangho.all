"use client";

import { useEffect } from "react";
import Link from "next/link";
import { GeminiChatPanel } from "@/components/gemini-chat-panel";
import { BirthdayCard } from "@/components/data-center/birthday-card";
import { AiPredictionCard } from "@/components/home/ai-prediction-card";
import { KayfabeIntro } from "@/components/home/kayfabe-intro";
import { CurrentChampionsCard } from "@/components/home/current-champions-card";
import { KpiStrip } from "@/components/home/kpi-strip";
import { PageviewRisersCard } from "@/components/home/pageview-risers-card";
import { PleAiScoreboard } from "@/components/ple-ai-scoreboard";
import { LeaderboardPreview } from "@/components/leaderboard-preview";
import { NextPleCountdownCard } from "@/components/next-ple-countdown-card";
import { WweArenaShell } from "@/components/wwe-arena-shell";

export default function HomePage() {
  useEffect(() => {
    window.scrollTo({ top: 0, left: 0, behavior: "auto" });
  }, []);

  return (
    <WweArenaShell>
      {/* 인트로는 이 화면에만 선다 — 제품 화면·공유 링크는 막지 않는다 */}
      <KayfabeIntro />
      <div className="flex flex-col">
        {/*
         * ── 히어로 (KAYFABE 2.0 §2) ─────────────────────────────────────
         * **비디오를 지우지 않았다.** 화면 전체를 먹던 것을 왼쪽 칸 안으로
         * 줄였을 뿐이다 — 오른쪽은 실제 AI 예측이 선다. 첫 화면에서
         * "무엇을 하는 서비스인가"와 "그래서 지금 뭘 아는가"가 같이 보여야 한다.
         */}
        {/*
         * **밴드는 전폭이고 안쪽만 폭을 잡는다.** 경계가 화면 끝까지 닿아야
         * 아래 구역과 갈리는 선이 의도로 읽힌다 — 가운데만 색이 다르면
         * 카드 하나가 커진 것처럼 보인다. 글자·테두리는 토큰 그대로다:
         * 밴드는 밝은 면이라 대비 방향이 바뀌지 않는다.
         */}
        <section className="arena-band relative w-full py-10 sm:py-14">
          <div className="mx-auto w-full max-w-6xl px-4">
            <div className="grid grid-cols-1 items-center gap-6 lg:grid-cols-[minmax(0,1fr)_minmax(0,26rem)] lg:gap-10">
              <div className="min-w-0">
                <p className="font-sport text-sm tracking-[0.3em] text-brand-link">KAYFABE</p>
                <h1 className="mt-3 font-sport text-4xl leading-[1.05] text-foreground sm:text-5xl lg:text-6xl">
                  WWE DATA &<br />
                  PREDICTION
                  <br />
                  PLATFORM
                </h1>
                <p className="mt-4 max-w-lg text-base text-muted-foreground sm:text-lg">
                  경기를 예측하고 데이터를 분석합니다.
                </p>

                <div className="mt-6 flex flex-wrap items-center gap-3">
                  <Link
                    href="/ple"
                    className="inline-flex h-10 items-center rounded-full bg-primary px-5 text-sm font-semibold text-primary-foreground transition-colors hover:bg-brand-hover"
                  >
                    PLE 예측하기
                  </Link>
                  <Link
                    href="/rankings"
                    className="inline-flex h-10 items-center rounded-full border border-border bg-card px-5 text-sm font-semibold text-foreground transition-colors hover:bg-card-2"
                  >
                    랭킹 보기
                  </Link>
                </div>

                {/* 골드 블러(`hero-title-backdrop`)는 뺐다 — 크림 면 위에서
                    다시 번짐으로 읽힌다. 영상 자체가 이미 어두운 덩어리라
                    뒤에 빛을 깔 이유도 없다. */}
                <div className="relative mt-7 max-w-lg">
                  <video
                    className="hero-ring-glow relative z-10 aspect-video w-full rounded-2xl border border-border object-cover"
                    src="/intro/kayfabe-hero.mp4"
                    poster="/intro/kayfabe-hero-poster.jpg"
                    autoPlay
                    loop
                    muted
                    playsInline
                    preload="metadata"
                    aria-label="KAYFABE · WWE PLE 예측 게임 인트로 영상"
                  />
                </div>
              </div>

              {/* 오른쪽 기둥은 AI 예측이 주인공이고 생일은 그 아래 곁다리다.
                  홈에서는 셋만 — 히어로가 길어지면 영상·CTA가 접힌다. */}
              <div className="flex w-full flex-col gap-4">
                <AiPredictionCard className="w-full" />
                <BirthdayCard limit={3} className="rounded-2xl p-5 sm:p-6" />
              </div>
            </div>
          </div>
        </section>

        {/* ── KPI — 실제 수치만 (§7·§12) · 상자 없는 점수판 한 줄 ────────── */}
        <section className="mx-auto w-full max-w-6xl px-4 pt-8 pb-10" aria-label="서비스 현황">
          <KpiStrip />
        </section>

        {/*
         * ── 메인 이벤트 — 다음 PLE (§4) ───────────────────────────────────
         * 홈 하단의 유일한 「면」이다. 나머지 구역은 상자 없이 굵은 선으로 연다 —
         * 같은 카드 여섯 장이 나란하던 것이 위계를 평평하게 만들었다(2026-12-28).
         */}
        <NextPleCountdownCard />

        {/* ── 현재 챔피언 · 급상승 (§6) — 예측 순위는 아래로 내렸다(2026-12-28) ── */}
        <section className="mx-auto w-full max-w-6xl px-4 py-10">
          <div className="grid grid-cols-1 gap-10 lg:grid-cols-[minmax(0,5fr)_minmax(0,7fr)]">
            <CurrentChampionsCard />
            {/* 데이터가 없으면 스스로 사라진다 — 그때 순위표가 혼자 남는다. */}
            <PageviewRisersCard />
          </div>
        </section>

        {/* ── AI 예측 기록 (§5) — KPI의 AI 칸이 `#ai-record`로 여기를 가리킨다 ── */}
        <div className="pb-10">
          <PleAiScoreboard />
        </div>

        {/* ── 예측 순위 — 참가자가 적어 홈 위쪽에서 내렸다. 데이터가 쌓이면 다시 올린다. ── */}
        <section className="mx-auto w-full max-w-6xl px-4 pb-10">
          <LeaderboardPreview className="lg:max-w-xl" />
        </section>

        {/* 챗은 입력하는 자리라 상자를 남긴다 — 하단에서 면이 있는 것은 이것과 다음 PLE뿐이다.
            대화가 비면 입력창 높이만 차지하고, 쌓이면 max-h까지 자란 뒤 안에서 스크롤한다. */}
        <section className="mx-auto w-full max-w-6xl px-4 pb-12" aria-labelledby="home-chat-title">
          <div className="rounded-2xl border border-border bg-card p-5 sm:p-6">
            <h2 id="home-chat-title" className="text-lg font-bold text-foreground">
              Gemini에게 물어보기
            </h2>
            <GeminiChatPanel className="mt-3 h-auto min-h-0 max-h-[min(60dvh,560px)]" />
          </div>
        </section>
      </div>
    </WweArenaShell>
  );
}
