"use client";

import Link from "next/link";
import type { DataCenterMatch } from "@/lib/data-center-api";
import { PleLogoPlate } from "@/components/wwe-logos";
import { WrestlerAvatar } from "@/components/wrestler-photo";
import { wrestlerPhoto } from "@/lib/wrestler-photos";
import { cn } from "@/lib/utils";

/** 다인전에서 얼굴로 세울 사람 수 — 럼블 30명을 다 늘어놓지 않는다. */
const MAX_FACES = 6;

/**
 * 경기 한 줄 (2026-12-29 재구성 — 「AI 티」 정리).
 *
 * 상자·형식 칩·상태 아이콘을 걷고 **대회 로고 · 경기명 · 승자 · 상대 얼굴** 한 줄로 눕혔다.
 * 승자는 색만이 아니라 「승」 글자와 함께 둔다(DESIGN §2 적중/실패 짝의 조건). 승자를
 * 되짚지 못한 끝난 경기는 그렇다고 적는다 — 없는 결과를 채우지 않는다.
 */
export function MatchRowCard({ match, className }: { match: DataCenterMatch; className?: string }) {
  const finished = match.status === "finished";
  const winner = match.winnerName;
  const others = match.participants.filter((name) => name !== winner);
  const faces = others.slice(0, MAX_FACES);
  const rest = others.length - faces.length;
  const date = `${match.year}${match.month ? `.${String(match.month).padStart(2, "0")}` : ""}`;

  return (
    <article className={cn("flex items-center gap-4 py-3.5", className)}>
      <Link
        href={`/results/${encodeURIComponent(match.eventSlug)}`}
        className="hidden w-24 shrink-0 flex-col items-center gap-1 sm:flex"
        aria-label={`${match.eventLabel} 결과`}
      >
        <PleLogoPlate slug={match.eventSlug} className="h-9 w-24 px-2 py-1" imgClassName="h-6" />
        <span className="text-xs tabular-nums text-muted-foreground">{date}</span>
      </Link>

      <div className="min-w-0 flex-1">
        <p className="text-xs text-muted-foreground sm:hidden">
          {match.eventLabel} · {date}
        </p>
        <p className="font-semibold leading-snug text-foreground">
          {match.title}
          {match.isTitleMatch && (
            <span className="ml-2 text-xs font-semibold text-brand-link">타이틀전</span>
          )}
        </p>

        <div className="mt-1.5 flex min-w-0 flex-wrap items-center gap-x-3 gap-y-1 text-sm">
          {winner ? (
            <Link
              href={`/records/${encodeURIComponent(winner)}`}
              className="inline-flex items-center gap-1.5 font-semibold text-foreground hover:underline"
            >
              <span className="rounded-sm bg-chart-win px-1.5 text-xs font-bold text-white">
                승
              </span>
              <WrestlerAvatar photo={wrestlerPhoto(winner)} className="size-7" />
              {winner}
            </Link>
          ) : (
            <span className="text-xs text-muted-foreground">
              {finished ? "승자 기록 없음" : "예정"}
            </span>
          )}
          {faces.length > 0 && (
            <span className="inline-flex min-w-0 items-center gap-2 text-muted-foreground">
              <span className="text-xs">vs</span>
              <span className="flex shrink-0 -space-x-2">
                {faces.map((name) => (
                  <WrestlerAvatar
                    key={name}
                    photo={wrestlerPhoto(name)}
                    className="size-7 ring-2 ring-background"
                  />
                ))}
              </span>
              <span className="truncate">
                {faces.map((name, index) => (
                  <span key={name}>
                    {index > 0 && ", "}
                    <Link
                      href={`/records/${encodeURIComponent(name)}`}
                      className="hover:text-foreground hover:underline"
                    >
                      {name}
                    </Link>
                  </span>
                ))}
                {rest > 0 && ` 외 ${rest}명`}
              </span>
            </span>
          )}
        </div>
      </div>
    </article>
  );
}
