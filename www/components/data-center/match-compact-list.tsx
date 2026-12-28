"use client";

import { Fragment } from "react";
import Link from "next/link";
import { CheckCircle2, CalendarClock } from "lucide-react";
import type { DataCenterMatch } from "@/lib/data-center-api";
import { cn } from "@/lib/utils";

/**
 * 경기 목록의 **조밀한 판** — 데이터 센터 허브의 「최근 경기」 전용.
 *
 * `MatchRowCard`는 경기 하나를 카드 한 장(약 120px)으로 세운다. 경기 전체 목록에선
 * 그게 맞지만, 허브에서 다섯 장을 쌓으면 「최근에 무슨 경기가 있었나」 한 구역이
 * 화면 한 장을 먹었다. 여기서는 **한 경기 = 한 줄**이고 담는 정보는 카드와 같다
 * (대회 · 연월 · 타이틀전 · 형식 · 경기명 · 참가자와 승자 · 상태 · 링크 전부).
 *
 * - 넓은 화면: 대회·날짜 | 경기명 | 참가자 | 상태 네 칸을 한 줄에 세운다.
 * - 좁은 화면(390px): 같은 순서로 세 줄로 접힌다 — 표처럼 가로 스크롤을 만들지 않는다.
 *
 * 승자는 **색만으로 말하지 않는다** (§13) — 굵기 + 「승」 글자 + 녹색을 함께 단다.
 * 진 쪽은 죽인 글자색으로 물러난다.
 */
export function MatchCompactList({ matches }: { matches: readonly DataCenterMatch[] }) {
  return (
    <ul className="divide-y divide-border rounded-xl border border-border bg-card">
      {matches.map((match) => (
        <li key={`${match.eventSlug}-${match.matchKey}`}>
          <MatchCompactRow match={match} />
        </li>
      ))}
    </ul>
  );
}

function MatchCompactRow({ match }: { match: DataCenterMatch }) {
  const finished = match.status === "finished";

  return (
    <div className="grid grid-cols-[minmax(0,1fr)_auto] gap-x-3 gap-y-0.5 px-4 py-2 md:py-2.5 md:grid-cols-[9.5rem_minmax(0,1fr)_minmax(0,1.3fr)_auto] md:items-center">
      {/* 대회 · 연월 */}
      <div className="flex min-w-0 items-baseline gap-2">
        <Link
          href={`/data-center/ple?event=${match.eventSlug}`}
          className="truncate text-xs font-semibold text-brand-link underline-offset-4 hover:underline"
        >
          {match.eventLabel}
        </Link>
        <span className="shrink-0 text-xs tabular-nums text-muted-foreground">
          {match.year}
          {match.month ? `.${String(match.month).padStart(2, "0")}` : ""}
        </span>
      </div>

      {/* 상태 — 모바일에선 첫 줄 오른쪽, 넓은 화면에선 맨 끝 칸 */}
      <span
        className={cn(
          "inline-flex items-center gap-1 justify-self-end text-xs md:order-last",
          finished ? "text-muted-foreground" : "text-brand-link",
        )}
      >
        {finished ? (
          <CheckCircle2 className="size-3" aria-hidden />
        ) : (
          <CalendarClock className="size-3" aria-hidden />
        )}
        {finished ? "종료" : "예정"}
      </span>

      {/* 경기명 + 타이틀전 · 형식 */}
      <div className="col-span-2 flex min-w-0 flex-wrap items-center gap-x-1.5 gap-y-1 md:col-span-1">
        <span className="min-w-0 truncate text-sm text-foreground" title={match.title}>
          {match.title}
        </span>
        {match.isTitleMatch && (
          <span className="shrink-0 rounded-md border border-brand-400/40 px-1.5 text-xs font-semibold text-brand-link">
            타이틀전
          </span>
        )}
        <span className="shrink-0 rounded-md border border-border px-1.5 text-xs text-muted-foreground">
          {match.format === "multi" ? "다인전" : "싱글"}
        </span>
      </div>

      {/* 참가자 — 승자 강조, 나머지 죽임 */}
      <div className="col-span-2 min-w-0 text-sm md:col-span-1">
        {match.participants.map((name, index) => {
          const won = match.winnerName === name;
          return (
            <Fragment key={name}>
              {index > 0 && <span className="px-1 text-xs text-muted-foreground">vs</span>}
              <Link
                href={`/records/${encodeURIComponent(name)}`}
                className={cn(
                  "underline-offset-4 hover:underline",
                  won ? "font-semibold text-foreground" : "text-muted-foreground",
                )}
              >
                {won && (
                  <span className="mr-1 rounded-sm bg-chart-win/10 px-1 text-xs font-bold text-chart-win">
                    승
                  </span>
                )}
                {name}
              </Link>
            </Fragment>
          );
        })}
        {finished && !match.winnerName && (
          <span className="ml-2 text-xs text-muted-foreground">
            · 승자를 되짚지 못했습니다 — 없는 결과를 채우지 않습니다
          </span>
        )}
      </div>
    </div>
  );
}
