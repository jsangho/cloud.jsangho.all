"use client";

import Link from "next/link";
import {
  getPleCountdownDays,
  getPleStatusBadge,
  pickFeaturedPle,
  WWE_PLE_MAIN,
  type PleEvent,
} from "@/lib/wwe-ple";
import { getPleDetailBySlug } from "@/lib/wwe-ple-detail";
import { getPleMatches } from "@/lib/wwe-ple-matches";
import { cn } from "@/lib/utils";

/**
 * 대회 로고 — `public/ple/hero/` 의 흰 글자 로고(투명 배경). 연도·회차 접미사를 떼고
 * 찾는다(`royal-rumble-2027` → `royal-rumble`). 없는 대회는 로고 없이 이름만 선다.
 */
const PLE_LOGOS: Record<string, string> = {
  "royal-rumble": "/ple/hero/1_royal_rumble.webp",
  "elimination-chamber": "/ple/hero/2_elimination_chamber.webp",
  wrestlemania: "/ple/hero/4_wrestlemania.webp",
  backlash: "/ple/hero/5_backlash.webp",
  "night-of-champions": "/ple/hero/7_night_of_champions.webp",
  summerslam: "/ple/hero/8_summerslam.webp",
  "money-in-the-bank": "/ple/hero/9_money_in_the_bank.webp",
  "crown-jewel": "/ple/hero/10_crown_jewel.webp",
  "survivor-series": "/ple/hero/11_survivor_series_war.webp",
};

function pleLogo(slug: string): string | undefined {
  return PLE_LOGOS[slug.replace(/-\d+$/, "")];
}

/** 다음 대회 뒤에 이어 보여 줄 대회 수. */
const FOLLOWING_SHOWN = 2;

type NextPleCountdownCardProps = {
  className?: string;
};

/** 날짜·장소를 한 줄로. `formatPleSchedule`의 📅 는 윈도우에서 빈 네모로 깨져 쓰지 않는다. */
function scheduleLine(ple: PleEvent): string {
  return [ple.dateLabel, ple.venue].filter(Boolean).join(" · ");
}

/** 다음 대회 **뒤에** 열리는 메인 로스터 대회 — 날짜를 지어내지 않고 정적 일정표만 읽는다. */
function pickFollowing(featured: PleEvent): PleEvent[] {
  const upcoming = WWE_PLE_MAIN.filter((event) => {
    const variant = getPleStatusBadge(event).variant;
    return variant === "open" || variant === "deadline";
  });
  const index = upcoming.findIndex((event) => event.slug === featured.slug);
  return upcoming.slice(index + 1, index + 1 + FOLLOWING_SHOWN);
}

/**
 * 홈의 다음 PLE — **메인 이벤트 띠**다 (2026-12-28).
 *
 * 홈 하단이 같은 카드 여섯 장이라 무엇이 주인공인지 안 읽혔다(slop-audit LAYOUT-07).
 * 다음 대회는 전폭 띠로 세우고, 레슬링다움은 CSS로 그린 장식이 아니라 **실제 대회 로고**
 * (`public/ple/hero/`)가 맡는다(VISUAL-06). 대회색 줄은 뺐다 — 로열럼블 레드가 D-day 위에
 * 전폭으로 깔리면 LIVE 레드로 읽힌다(로고에 이미 대회색이 있다). 로고가 흰 글자라 띠는 어둡다 — 띠에 `dark`
 * 를 걸어 그 안에서만 다크 토큰을 쓴다(새 색 없음 · `/sandbox/careers` 와 같은 방식).
 *
 * 대진이 아직 없으면 「예측하러 가기」라고 부르지 않는다 — 들어가도 고를 경기가 없다.
 */
export function NextPleCountdownCard({ className }: NextPleCountdownCardProps) {
  const next = pickFeaturedPle();

  if (!next) {
    return (
      <section className={cn("mx-auto w-full max-w-6xl px-4", className)}>
        <div className="flex flex-col items-center gap-3 border-y border-border py-8 text-center">
          <p className="text-sm text-muted-foreground">예정된 다음 PLE 일정이 아직 없습니다.</p>
          {/* 막다른 길로 두지 않는다(DESIGN §14 Empty) — 지난 대회 결과로 보낸다. */}
          <Link
            href="/results"
            className="inline-flex h-8 items-center rounded-full border border-border px-4 text-sm font-semibold text-foreground transition-colors hover:bg-surface-2"
          >
            지난 대회 결과 보기
          </Link>
        </div>
      </section>
    );
  }

  const days = getPleCountdownDays(next);
  const detail = getPleDetailBySlug(next.slug);
  const matchCount = getPleMatches(next.slug).length;
  const following = pickFollowing(next);
  const logo = pleLogo(next.slug);

  // 이어지는 대회에 레슬매니아가 있으면 띠 전체가 「그곳으로 가는 길」이 된다 — 없으면 그냥 다음 PLE.
  const destination = following.find((event) => event.slug.startsWith("wrestlemania"));

  return (
    <section
      aria-labelledby="next-ple-title"
      className={cn(
        // 진짜 다크 모드에서는 bg-card 가 캔버스와 1.1:1 이라 띠가 묻힌다 — 한 단 올리고 경계를 굵힌다.
        "dark border-y border-border bg-card text-foreground dark:border-y-2 dark:bg-card-2",
        className,
      )}
    >
      <div className="mx-auto w-full max-w-6xl px-4 py-8 sm:py-10">
        <p className="font-sport text-xl tracking-wide sm:text-2xl">
          {destination ? `ROAD TO ${destination.label.toUpperCase()}` : "다음 PLE"}
        </p>

        {/*
         * 로드 — 다음 대회가 크게, 이어지는 대회가 같은 선 위에 작게 선다 (2026-12-28 · 시안 J).
         * 점·선은 순서를 말하는 구조이지 장식이 아니다. 모바일에서는 세로로 쌓고 선을 뺀다.
         */}
        <ol className="relative mt-6 grid grid-cols-1 gap-8 md:grid-cols-[minmax(0,1.6fr)_minmax(0,1fr)_minmax(0,1fr)] md:gap-8 md:before:absolute md:before:top-[7px] md:before:right-2 md:before:left-2 md:before:h-0.5 md:before:bg-border md:before:content-['']">
          <li className="relative min-w-0">
            <span aria-hidden className="hidden size-4 rounded-full bg-primary md:block" />
            <div className="flex flex-wrap items-center gap-x-6 gap-y-3 md:mt-5">
              {logo && (
                // eslint-disable-next-line @next/next/no-img-element -- 정적 로고, images.unoptimized 설정
                <img
                  src={logo}
                  alt=""
                  aria-hidden
                  className="h-16 w-auto shrink-0 object-contain sm:h-24"
                />
              )}
              {days != null && (
                <p className="text-5xl font-bold tabular-nums sm:text-6xl">D-{days}</p>
              )}
            </div>
            <h2 id="next-ple-title" className="mt-4 font-sport text-2xl leading-tight sm:text-3xl">
              <Link
                href={`/ple/${next.slug}`}
                className="hover:underline focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foreground"
              >
                {next.label}
              </Link>
            </h2>
            <p className="mt-1 text-sm text-muted-foreground">
              {scheduleLine(next)}
              {next.highlight && <span className="text-foreground"> · {next.highlight}</span>}
            </p>
            {detail?.tagline && <p className="mt-3 max-w-xl text-base">{detail.tagline}</p>}
            <div className="mt-5 flex flex-wrap items-center gap-x-4 gap-y-2">
              <Link
                href={`/ple/${next.slug}`}
                className="inline-flex h-9 items-center rounded-full border border-border px-5 text-sm font-semibold transition-colors hover:bg-card-2 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foreground"
              >
                {matchCount > 0 ? `예측하러 가기 · ${matchCount}경기` : "대회 페이지 보기"}
              </Link>
              {matchCount === 0 && (
                <span className="text-sm text-muted-foreground">
                  대진이 발표되면 예측이 열립니다
                </span>
              )}
            </div>
          </li>

          {following.map((event) => {
            const eventDays = getPleCountdownDays(event);
            const eventLogo = pleLogo(event.slug);
            const isDestination = event === destination;
            return (
              <li key={event.slug} className="relative min-w-0">
                <span
                  aria-hidden
                  className={cn(
                    "hidden size-4 rounded-full border-2 bg-card md:block",
                    isDestination ? "border-brand-link" : "border-muted-foreground",
                  )}
                />
                <Link
                  href={`/ple/${event.slug}`}
                  className="group block focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foreground md:mt-5"
                >
                  {eventLogo && (
                    // eslint-disable-next-line @next/next/no-img-element -- 정적 로고
                    <img
                      src={eventLogo}
                      alt=""
                      aria-hidden
                      className="h-14 w-auto max-w-full object-contain sm:h-16"
                    />
                  )}
                  <p className="mt-3 text-3xl font-bold tabular-nums text-muted-foreground group-hover:text-foreground">
                    {eventDays != null ? `D-${eventDays}` : ""}
                  </p>
                  <p className="mt-1 text-sm text-muted-foreground group-hover:underline">
                    {event.label}
                    {event.dateLabel && <span> · {event.dateLabel}</span>}
                  </p>
                </Link>
              </li>
            );
          })}
        </ol>
      </div>
    </section>
  );
}
