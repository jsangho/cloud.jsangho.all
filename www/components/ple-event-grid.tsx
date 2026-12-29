"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import {
  formatPleMonth,
  formatPleSchedule,
  getPleStatusBadge,
  getPleAccentVar,
  isPleTbd,
  pickFeaturedPle,
  type PleEvent,
  type PleStatusBadge,
  WWE_PLE_LISTED,
} from "@/lib/wwe-ple";
import { cn } from "@/lib/utils";
import { PleLogoPlate } from "@/components/wwe-logos";

/** 대회 고유색 왼쪽 띠 — 색 정체성이 없는 대회는 띠도 없다(새 색을 만들지 않는다). */
function accentStyle(slug: string): { borderLeftColor: string } | undefined {
  const accent = getPleAccentVar(slug);
  return accent ? { borderLeftColor: `rgb(var(${accent}))` } : undefined;
}

type PleEventGridProps = {
  variant?: "compact" | "large";
  className?: string;
  onNavigate?: () => void;
  /** 링크 접두사 (기본 `/ple`, 결과 페이지는 `/results`) */
  hrefPrefix?: string;
  /** 가장 임박한 이벤트를 상단에 큰 피처드 카드로 분리 표시 */
  featured?: boolean;
  /**
   * 그릴 대회 목록. 기본은 노출 대회 전부다.
   *
   * 브랜드별로 칸을 나눠 세우는 쪽(`/results`)이 `WWE_PLE_MAIN`·`WWE_PLE_NXT`를
   * 따로 넘긴다. 이 컴포넌트는 나누는 규칙을 모르고 받은 것만 그린다.
   */
  events?: readonly PleEvent[];
};

const STATUS_CLASS: Record<PleStatusBadge["variant"], string> = {
  deadline: "ple-status-badge--deadline",
  done: "ple-status-badge--done",
  ended: "ple-status-badge--ended",
  open: "ple-status-badge--open",
  tbd: "ple-status-badge--tbd",
};

function resolveBadge(slug: string, base: PleStatusBadge): PleStatusBadge {
  if (typeof window === "undefined") return base;
  if (base.variant === "ended" || base.variant === "tbd") return base;
  try {
    if (localStorage.getItem(`ple-predicted-${slug}`) === "1") {
      return { label: "예측 참여 완료", variant: "done" };
    }
  } catch {
    /* ignore */
  }
  return base;
}

export function PleEventGrid({
  variant = "large",
  className,
  onNavigate,
  hrefPrefix = "/ple",
  featured = false,
  events = WWE_PLE_LISTED,
}: PleEventGridProps) {
  const isLarge = variant === "large";
  const [badges, setBadges] = useState<Record<string, PleStatusBadge>>({});

  useEffect(() => {
    const next: Record<string, PleStatusBadge> = {};
    for (const ple of events) {
      next[ple.slug] = resolveBadge(ple.slug, getPleStatusBadge(ple));
    }
    setBadges(next);
  }, [events]);

  // 피처드는 받은 목록 안에서 고른다 — 넘기지 않은 대회를 맨 위에 세우면
  // 브랜드별로 나눠 부른 쪽에서 남의 칸 대회가 올라온다.
  const featuredPle = featured ? pickFeaturedPle(events) : null;
  const gridEvents = featuredPle ? events.filter((ple) => ple.slug !== featuredPle.slug) : events;

  return (
    <>
      {featuredPle && (
        <Link
          href={`${hrefPrefix}/${featuredPle.slug}`}
          onClick={onNavigate}
          style={accentStyle(featuredPle.slug)}
          className={cn(
            // 평평한 카드 + 대회색 왼쪽 띠 — PLE 목록 카드와 같은 문법이다(2026-12-28 통일).
            "group relative mb-4 flex min-h-[10rem] w-full flex-col justify-end rounded-2xl border border-border bg-card p-5 text-left transition-colors hover:bg-card-2 sm:min-h-[12rem] sm:p-7",
            getPleAccentVar(featuredPle.slug) && "border-l-4",
          )}
        >
          <span className="ple-hero-tag absolute left-5 top-5 sm:left-7 sm:top-7">
            {(badges[featuredPle.slug] ?? getPleStatusBadge(featuredPle)).variant === "deadline"
              ? "마감임박"
              : "다음 예측 이벤트"}
          </span>
          <span
            className={cn(
              "ple-status-badge absolute right-5 top-5 sm:right-7 sm:top-7",
              STATUS_CLASS[(badges[featuredPle.slug] ?? getPleStatusBadge(featuredPle)).variant],
            )}
          >
            {(badges[featuredPle.slug] ?? getPleStatusBadge(featuredPle)).label}
          </span>
          <span className="font-sport text-4xl uppercase text-foreground sm:text-5xl">
            {featuredPle.label}
          </span>
          <span className="mt-2 block text-sm text-muted-foreground sm:text-base">
            {formatPleSchedule(featuredPle)}
            <span className="ple-chevron" aria-hidden />
            {featuredPle.highlight}
          </span>
        </Link>
      )}
      <ul
        className={cn(
          "m-0 w-full list-none p-0",
          isLarge
            ? "grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3"
            : "mx-auto flex max-w-5xl flex-wrap justify-center gap-2 sm:gap-2.5",
          className,
        )}
      >
        {gridEvents.map((ple) => {
          const tbd = isPleTbd(ple);
          const badge = badges[ple.slug] ?? getPleStatusBadge(ple);

          return (
            <li
              key={ple.slug}
              className={cn("min-w-0", !isLarge && "w-[calc(50%-0.25rem)] sm:w-[9.5rem]")}
            >
              <Link
                href={`${hrefPrefix}/${ple.slug}`}
                onClick={onNavigate}
                style={tbd ? undefined : accentStyle(ple.slug)}
                className={cn(
                  // 평평한 카드 + 대회색 왼쪽 띠 — PLE 목록 카드와 같은 문법이다(2026-12-28 통일).
                  "group relative flex h-full w-full min-w-0 flex-col rounded-xl border border-border bg-card text-left transition-colors hover:bg-card-2",
                  tbd && "opacity-70",
                  !tbd && getPleAccentVar(ple.slug) && "border-l-4",
                  isLarge ? "p-3 pb-4" : "px-2.5 py-2 text-xs sm:px-3 sm:text-sm",
                )}
              >
                {isLarge ? (
                  /* 큰 카드는 대회 로고가 얼굴이다(2026-12-29) — PLE 목록 카드와 같은 판. 월·상태는
                     로고 아래 한 줄로 내렸다(겹쳐 띄우던 두 배지를 걷었다). */
                  <>
                    <PleLogoPlate
                      slug={ple.slug}
                      className="mb-3 h-20"
                      imgClassName="h-12 max-h-full"
                    />
                    <span className="mb-1 flex items-center justify-between gap-2 px-1">
                      <span className="text-xs font-semibold text-muted-foreground">
                        {formatPleMonth(ple.month)}
                      </span>
                      <span className={cn("ple-status-badge", STATUS_CLASS[badge.variant])}>
                        {badge.label}
                      </span>
                    </span>
                  </>
                ) : (
                  <>
                    <span
                      className={cn(
                        "ple-status-badge absolute right-3 top-3 z-10",
                        STATUS_CLASS[badge.variant],
                      )}
                    >
                      {badge.label}
                    </span>
                    <span
                      className={cn("ple-month-badge absolute left-3 top-3", tbd && "opacity-60")}
                    >
                      {formatPleMonth(ple.month)}
                    </span>
                  </>
                )}

                <span
                  className={cn(
                    "block font-bold leading-tight tracking-tight",
                    "text-foreground",
                    isLarge ? "font-sport px-1 text-xl sm:text-2xl" : "font-semibold",
                  )}
                >
                  {ple.label}
                </span>

                <span
                  className={cn(
                    "mt-1.5 block leading-snug",
                    isLarge && "px-1",
                    "text-xs text-muted-foreground sm:text-sm",
                  )}
                >
                  {formatPleSchedule(ple)}
                </span>

                {isLarge && (
                  <span className="mt-2 block px-1 text-xs leading-snug text-muted-foreground">
                    {ple.highlight}
                  </span>
                )}
              </Link>
            </li>
          );
        })}
      </ul>
    </>
  );
}
