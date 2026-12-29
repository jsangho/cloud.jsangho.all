"use client";

import { useState } from "react";
import { StatTile } from "@/components/data-center/data-center-shell";
import type { BeltReigns, TitleReignRow } from "@/lib/data-center-api";
import { WrestlerAvatar } from "@/components/wrestler-photo";
import { wrestlerPhoto } from "@/lib/wrestler-photos";

/**
 * 벨트 역대 재위 (2026-12-28).
 *
 * **출처가 위 「보유자」와 다르다.** 보유자는 획득 이력 카탈로그를 센 값이고, 이 절은
 * 위키 타이틀 이력 문서를 그대로 옮긴 표다 — 둘의 숫자가 다를 수 있고 맞추지 않는다.
 *
 * 최근 것부터 세운다. 문서 순서(오래된 것부터)를 뒤집었을 뿐 다시 정렬하지 않는다 —
 * 날이 없는 옛 기록도 제자리에 남는다.
 */
const INITIAL_ROWS = 15;

/** `2025-01-01` → `2025.01.01`. 날이 없으면 「날짜 미상」. */
function formatWonOn(wonOn: string | null): string {
  return wonOn ? wonOn.replaceAll("-", ".") : "날짜 미상";
}

function formatDays(days: number): string {
  return `${days.toLocaleString("ko-KR")}일`;
}

function ReignRow({ reign }: { reign: TitleReignRow }) {
  return (
    <li className="flex flex-wrap items-center gap-x-3 gap-y-0.5 py-2.5">
      <span className="w-24 shrink-0 text-xs tabular-nums text-muted-foreground">
        {formatWonOn(reign.wonOn)}
      </span>
      <WrestlerAvatar
        photo={reign.champion ? wrestlerPhoto(reign.champion) : null}
        className="size-8"
      />
      <span className="min-w-0 flex-1">
        {reign.isVacancy ? (
          <span className="text-sm text-muted-foreground">공석</span>
        ) : (
          <span className="text-sm text-foreground">
            {reign.champion}
            {reign.reignNumber !== null && reign.reignNumber > 1 && (
              <span className="ml-1.5 text-xs tabular-nums text-muted-foreground">
                {reign.reignNumber}번째
              </span>
            )}
          </span>
        )}
        {reign.event && (
          <span className="block truncate text-xs text-muted-foreground">{reign.event}</span>
        )}
      </span>
      {!reign.isVacancy && (
        <span className="shrink-0 text-sm tabular-nums text-foreground">
          {reign.isCurrent && (
            <span className="mr-1.5 text-xs font-medium text-brand-link">진행 중</span>
          )}
          {reign.days === null ? (
            <span className="text-muted-foreground">—</span>
          ) : (
            formatDays(reign.days)
          )}
        </span>
      )}
    </li>
  );
}

export function BeltReignHistory({ data }: { data: BeltReigns }) {
  const [showAll, setShowAll] = useState(false);
  const { summary } = data;

  // 이력을 옮기지 못한 벨트 — 0을 세우지 않고 한 줄로 말한다.
  if (data.reigns.length === 0 || summary === null) {
    return (
      <p className="rounded-xl border border-dashed border-border bg-card/50 px-4 py-6 text-center text-sm text-muted-foreground">
        이 벨트의 역대 재위는 아직 옮겨 오지 못했습니다.
      </p>
    );
  }

  const newestFirst = [...data.reigns].reverse();
  const visible = showAll ? newestFirst : newestFirst.slice(0, INITIAL_ROWS);
  const { longest } = summary;
  const most = summary.mostReigns;

  return (
    <div className="flex flex-col gap-3">
      <div className="grid grid-cols-2 gap-3 lg:grid-cols-3">
        <StatTile
          value={summary.reignCount}
          label="역대 재위"
          note={`챔피언 ${summary.championCount}명(팀)`}
          tone="gold"
        />
        <StatTile
          value={longest ? formatDays(longest.days) : null}
          label="최장 재위"
          note={
            longest
              ? `${longest.champion}${longest.isCurrent ? " · 진행 중" : ""}`
              : "일수를 아는 재위가 없음"
          }
        />
        <StatTile
          value={`${summary.mostReignsCount}회`}
          label="최다 재위"
          note={
            most.length > 3
              ? `${most.slice(0, 3).join(" · ")} 외 ${most.length - 3}`
              : most.join(" · ")
          }
        />
      </div>

      <ul className="divide-y divide-border border-y border-border">
        {visible.map((reign) => (
          <ReignRow key={reign.order} reign={reign} />
        ))}
      </ul>

      {newestFirst.length > INITIAL_ROWS && (
        <button
          type="button"
          onClick={() => setShowAll((value) => !value)}
          className="self-start text-sm text-brand-link underline-offset-4 hover:underline"
        >
          {showAll
            ? "최근 것만 보기"
            : `전부 보기 (${newestFirst.length.toLocaleString("ko-KR")}줄)`}
        </button>
      )}

      <p className="text-xs text-muted-foreground">
        출처: 위키백과{" "}
        {data.sourceTitle && (
          <a
            href={`https://en.wikipedia.org/wiki/${encodeURIComponent(data.sourceTitle.replaceAll(" ", "_"))}`}
            target="_blank"
            rel="noreferrer"
            className="text-brand-link underline-offset-4 hover:underline"
          >
            {data.sourceTitle}
          </a>
        )}
        . 지금 재위의 일수는 {formatWonOn(data.today)}(KST)까지 셉니다.
        {summary.undated > 0 &&
          ` 날짜가 기록되지 않은 재위 ${summary.undated}건은 최장 재위 비교에서 뺐습니다.`}
      </p>
    </div>
  );
}
