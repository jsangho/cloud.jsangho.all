"use client";

import { PhotoCredits, WrestlerAvatar } from "@/components/wrestler-photo";
import { wrestlerPhoto } from "@/lib/wrestler-photos";
import { useMemo, useState } from "react";
import { ChevronDown } from "lucide-react";
import { cn } from "@/lib/utils";
import { WrestlerFormChart } from "@/components/records/wrestler-form-chart";
import { resolveCompetitorInfo } from "@/lib/wrestler-info";
import type { CompetitorProfile, CompetitorMatchRecord } from "@/lib/records-api";
import type { TitleAcquisition } from "@/lib/title-history-api";
import { formatChampionshipDate } from "@/lib/wwe-current-champions";

const RESULT_LABEL: Record<string, string> = {
  win: "승",
  loss: "패",
  "no-contest": "무효",
  pending: "예정",
};

/**
 * 커리어 연대표 한 칸. 타이틀 획득과 PLE 경기를 같은 모양으로 눕혀 한 줄에 섞는다.
 * `on`이 null이면 "날짜 미상"이고, 그 자체로 정상이다.
 */
type CareerEntry = {
  kind: "title" | "match";
  on: string | null;
  label: string;
  at: string;
  result?: "win" | "loss" | "no-contest" | "pending";
  key: string;
};

type FilterResult = "all" | CompetitorMatchRecord["result"];
type FilterFormat = "all" | "singles" | "multi";

type CompetitorRecordViewState = {
  q: string;
  result: FilterResult;
  format: FilterFormat;
  titleHistoryOpen: boolean;
};

const initialState: CompetitorRecordViewState = {
  q: "",
  result: "all",
  format: "all",
  titleHistoryOpen: false,
};

function pct(n: number): string {
  const v = Math.round(n * 100);
  return `${v}%`;
}

function winRate(wins: number, losses: number): string {
  const denom = wins + losses;
  if (denom <= 0) return "-";
  return pct(wins / denom);
}

function badgeClass(result: CompetitorMatchRecord["result"]) {
  switch (result) {
    case "win":
      return "border-chart-win/50 text-chart-win";
    case "loss":
      return "border-live/50 text-live";
    case "pending":
      return "border-border text-muted-foreground";
    case "no-contest":
      return "border-border text-muted-foreground";
  }
}

function accentClass(result: CompetitorMatchRecord["result"]) {
  switch (result) {
    case "win":
      return "border-l-chart-win";
    case "loss":
      return "border-l-live";
    case "pending":
      return "border-l-border";
    case "no-contest":
      return "border-l-border";
  }
}

function labelFor(result: CompetitorMatchRecord["result"]) {
  switch (result) {
    case "win":
      return "승";
    case "loss":
      return "패";
    case "pending":
      return "대기";
    case "no-contest":
      return "무효";
  }
}

function groupByPle(matches: CompetitorMatchRecord[]) {
  const map = new Map<string, CompetitorMatchRecord[]>();
  for (const m of matches) {
    const key = `${m.slug}::${m.pleLabel}`;
    const cur = map.get(key) ?? [];
    cur.push(m);
    map.set(key, cur);
  }
  return Array.from(map.entries()).map(([key, items]) => {
    const [slug, pleLabel] = key.split("::") as [string, string];
    return { slug, pleLabel, items };
  });
}

function participantIncludesCompetitor(participantName: string, competitorName: string): boolean {
  const info = resolveCompetitorInfo(participantName);
  if (info.members.length > 0) {
    return info.members.some((m) => m.ringName === competitorName);
  }
  return participantName === competitorName;
}

function isTitleMatchTitle(title: string): boolean {
  const t = title.toLowerCase();
  if (t.includes("money in the bank") && t.includes("ladder")) return false;
  return /championship|챔피언십/i.test(title);
}

function ProfileStat({ label, value }: { label: string; value: string }) {
  return (
    <div className="border-l-2 border-border pl-2.5">
      <span className="text-xs text-muted-foreground">{label}</span>{" "}
      <span className="text-xs font-semibold text-foreground">{value}</span>
    </div>
  );
}

function CompetitorProfileHeader({
  name,
  realName,
  birthDate,
  heightCm,
  weightKg,
}: {
  name: string;
  realName?: string | null;
  birthDate?: string | null;
  heightCm?: number | null;
  weightKg?: number | null;
}) {
  const info = resolveCompetitorInfo(name);
  const members = info.members.map((m) => m.ringName).filter(Boolean);
  const hasProfileStats = !!(realName || birthDate || heightCm || weightKg);
  // 팀·자유 사진 없는 선수는 사진 칸을 아예 두지 않는다 — 큰 빈 원은 자리만 차지한다.
  const photo = wrestlerPhoto(name);

  return (
    <section>
      {/* 사진이 이 화면의 얼굴이다 — 크게 세운다(2026-12-29 사용자). 좁은 화면에선 위아래로. */}
      <div className="flex flex-col gap-5 sm:flex-row sm:items-end sm:gap-8">
        {photo && <WrestlerAvatar photo={photo} className="size-40 sm:size-56" />}
        <div className="min-w-0 sm:pb-2">
          <div className="flex flex-wrap items-center gap-2">
            <h1 className="font-sport text-5xl leading-none text-foreground sm:text-6xl">
              {info.ringName}
            </h1>
            <span className="rounded-md border border-border px-2 py-0.5 text-xs font-semibold text-muted-foreground">
              {info.kindLabel}
            </span>
          </div>

          {members.length > 1 ? (
            <p className="mt-1.5 text-xs font-medium leading-relaxed text-muted-foreground">
              멤버 {members.join(" · ")}
            </p>
          ) : null}

          {hasProfileStats ? (
            <div className="mt-3 flex flex-wrap gap-2">
              {realName ? <ProfileStat label="실제이름" value={realName} /> : null}
              {birthDate ? (
                <ProfileStat label="생년월일" value={formatChampionshipDate(birthDate)} />
              ) : null}
              {heightCm ? <ProfileStat label="키" value={`${heightCm}cm`} /> : null}
              {weightKg ? <ProfileStat label="몸무게" value={`${weightKg}kg`} /> : null}
            </div>
          ) : null}
        </div>
      </div>
      {photo && <PhotoCredits items={[{ name: info.ringName, photo }]} className="mt-3" />}
    </section>
  );
}

function NameChip({ name, highlight }: { name: string; highlight?: boolean }) {
  return (
    <span
      className={cn(
        "inline-flex rounded-lg border px-2 py-0.5 text-xs font-semibold",
        highlight
          ? "border-brand-300 dark:border-brand-600/50 bg-brand-50 dark:bg-brand-950/30 text-brand-800 dark:text-brand-100"
          : "border-border text-foreground",
      )}
    >
      {name}
    </span>
  );
}

function MatchRecordCard({
  match,
  competitorName,
}: {
  match: CompetitorMatchRecord;
  competitorName: string;
}) {
  const opponents = match.opponents ?? [];
  const showParticipants = match.format === "multi" && (match.participants?.length ?? 0) > 0;
  const isTitle = isTitleMatchTitle(match.title);

  return (
    <li className={cn("border-b border-l-4 border-border py-4 pl-4", accentClass(match.result))}>
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div className="min-w-0 flex-1 space-y-2">
          <div className="flex flex-wrap items-center gap-2">
            <span className="rounded-md border border-border px-2 py-0.5 text-xs font-bold uppercase tracking-wide text-muted-foreground">
              {match.format}
            </span>
            {isTitle ? (
              <span className="rounded-md border border-brand-300 dark:border-brand-700/60 bg-brand-50 dark:bg-brand-950/30 px-2 py-0.5 text-xs font-bold text-brand-700 dark:text-brand-200">
                타이틀
              </span>
            ) : null}
            {match.wasChampion ? (
              <span className="rounded-md border border-brand-300 dark:border-brand-700/50 bg-brand-50 dark:bg-brand-950/30 px-2 py-0.5 text-xs font-bold text-brand-700 dark:text-brand-200">
                챔피언
              </span>
            ) : null}
          </div>

          <h3 className="text-base font-bold leading-snug text-foreground">{match.title}</h3>

          {opponents.length > 0 ? (
            <div>
              <p className="mb-1.5 text-xs font-bold text-muted-foreground">상대</p>
              <div className="flex flex-wrap gap-1.5">
                {opponents.map((name) => (
                  <NameChip key={name} name={name} />
                ))}
              </div>
            </div>
          ) : null}

          {showParticipants ? (
            <div>
              <p className="mb-1.5 text-xs font-bold text-muted-foreground">참가자</p>
              <div className="flex flex-wrap gap-1.5">
                {(match.participants ?? []).map((name) => (
                  <NameChip
                    key={name}
                    name={name}
                    highlight={participantIncludesCompetitor(name, competitorName)}
                  />
                ))}
              </div>
            </div>
          ) : null}

          {match.winnerName ? (
            <p className="text-xs font-medium text-muted-foreground">
              승자 <span className="font-semibold text-chart-win">{match.winnerName}</span>
            </p>
          ) : null}
        </div>

        <span
          className={cn(
            "shrink-0 rounded-full border px-3 py-1 text-xs font-bold",
            badgeClass(match.result),
          )}
        >
          {labelFor(match.result)}
        </span>
      </div>
    </li>
  );
}

export function CompetitorRecordView({
  profile,
  titleHistory = [],
}: {
  profile: CompetitorProfile;
  titleHistory?: TitleAcquisition[];
}) {
  const [state, setState] = useState<CompetitorRecordViewState>(initialState);
  const patchState = (patch: Partial<CompetitorRecordViewState>) =>
    setState((prev) => ({ ...prev, ...patch }));
  const titleBeltCounts = useMemo(() => {
    const map = new Map<string, number>();
    for (const h of titleHistory) {
      map.set(h.beltName, (map.get(h.beltName) ?? 0) + 1);
    }
    return Array.from(map.entries()).sort((a, b) => b[1] - a[1]);
  }, [titleHistory]);

  /**
   * 커리어 연대표 — **타이틀 획득과 PLE 경기를 한 줄로 합친다.**
   *
   * 합치는 이유는 타이틀만으로는 대부분이 빈칸이기 때문이다. 현 로스터 169명 중
   * 타이틀 이력이 있는 건 66명뿐이고, 나머지 103명은 경기 기록만 있다
   * (2026-10-20 실측).
   *
   * 날짜가 없는 항목은 **맨 뒤 `미상` 묶음**으로 보낸다 — 추측해 끼우면 연대표가
   * 거짓 순서를 말한다. 같은 날에 둘이 겹치면 **타이틀을 먼저** 놓는다(그날의
   * 사건 중 타이틀 교체가 더 큰 일이다).
   */
  const careerTimeline = useMemo(() => {
    const entries: CareerEntry[] = [
      ...titleHistory.map((h) => ({
        kind: "title" as const,
        on: h.wonOn ?? null,
        label: h.beltName,
        at: h.eventLabel ?? h.wonAt,
        key: `t:${h.beltName}:${h.wonAt}:${h.matchKey ?? ""}`,
      })),
      ...profile.matches.map((m) => ({
        kind: "match" as const,
        on: m.eventDate ?? null,
        label: m.title,
        at: m.pleLabel,
        result: m.result,
        key: `m:${m.slug}:${m.matchKey}`,
      })),
    ];
    entries.sort((a, b) => {
      if (a.on === b.on) return a.kind === b.kind ? 0 : a.kind === "title" ? -1 : 1;
      if (!a.on) return 1;
      if (!b.on) return -1;
      return a.on < b.on ? -1 : 1;
    });

    const groups: { year: string; items: CareerEntry[] }[] = [];
    for (const e of entries) {
      const year = e.on ? e.on.slice(0, 4) : "미상";
      const last = groups[groups.length - 1];
      if (last && last.year === year) last.items.push(e);
      else groups.push({ year, items: [e] });
    }
    return groups;
  }, [titleHistory, profile.matches]);

  const titleTimeline = careerTimeline;

  const titleSpan = useMemo(() => {
    const years = titleTimeline.filter((g) => g.year !== "미상").map((g) => g.year);
    if (years.length === 0) return null;
    const first = years[0];
    const last = years[years.length - 1];
    return first === last ? first : `${first}~${last}`;
  }, [titleTimeline]);

  const filtered = useMemo(() => {
    const q = state.q.trim().toLowerCase();
    return profile.matches.filter((m) => {
      if (state.result !== "all" && m.result !== state.result) return false;
      if (state.format !== "all" && m.format !== state.format) return false;
      if (!q) return true;
      const hay = [
        m.pleLabel,
        m.slug,
        m.title,
        m.matchKey,
        ...(m.opponents ?? []),
        ...(m.participants ?? []),
      ]
        .join(" ")
        .toLowerCase();
      return hay.includes(q);
    });
  }, [profile.matches, state.format, state.q, state.result]);

  const singles = useMemo(() => filtered.filter((m) => m.format === "singles"), [filtered]);
  const multi = useMemo(() => filtered.filter((m) => m.format === "multi"), [filtered]);

  const grouped = useMemo(() => groupByPle(filtered), [filtered]);

  return (
    <div className="space-y-12">
      <CompetitorProfileHeader
        name={profile.name}
        realName={profile.realName}
        birthDate={profile.birthDate}
        heightCm={profile.heightCm}
        weightKg={profile.weightKg}
      />

      <section className="border-t-2 border-foreground pt-3">
        <div className="flex flex-wrap items-end justify-between gap-2">
          <div>
            <h2 className="text-lg font-bold text-foreground sm:text-xl">역대 벨트 획득</h2>
            <p className="mt-0.5 text-xs font-medium text-muted-foreground">
              벨트 {titleHistory.length}회 · 경기 {profile.matches.length}건
              {titleSpan ? ` · ${titleSpan}` : ""}
            </p>
          </div>
        </div>

        {titleHistory.length === 0 ? (
          <div className="mt-3 py-6 text-sm text-muted-foreground">벨트 획득 기록이 없습니다.</div>
        ) : (
          <div className="mt-4 space-y-4">
            <div className="border-t border-border pt-3">
              <p className="text-xs font-bold text-muted-foreground">벨트별 획득</p>
              <div className="mt-2 flex flex-wrap gap-2">
                {titleBeltCounts.map(([belt, count]) => (
                  <span
                    key={belt}
                    className="inline-flex items-center gap-2 rounded-lg border border-brand-200 dark:border-brand-800/40 bg-brand-50 dark:bg-brand-950/20 px-2.5 py-1 text-xs font-semibold text-brand-800 dark:text-brand-100"
                  >
                    <span className="text-brand-800 dark:text-brand-100">{belt}</span>
                    <span className="rounded-md bg-brand-100 dark:bg-brand-900/30 px-1.5 py-0.5 text-xs font-bold text-brand-700 dark:text-brand-200">
                      {count}
                    </span>
                  </span>
                ))}
              </div>
            </div>

            <div className="border-t border-border pt-3">
              <button
                type="button"
                onClick={() => patchState({ titleHistoryOpen: !state.titleHistoryOpen })}
                aria-expanded={state.titleHistoryOpen}
                aria-controls="title-acquisition-history"
                className="flex w-full items-center justify-between gap-2 rounded-lg text-left transition-colors hover:bg-surface-2"
              >
                <span className="text-xs font-bold text-muted-foreground">
                  커리어 연대표
                  <span className="ml-1.5 font-semibold text-muted-foreground">
                    ({titleHistory.length})
                  </span>
                </span>
                <ChevronDown
                  className={cn(
                    "h-4 w-4 shrink-0 text-brand-700/70 dark:text-brand-200/70 transition-transform duration-200",
                    state.titleHistoryOpen && "rotate-180",
                  )}
                  aria-hidden
                />
              </button>
              {state.titleHistoryOpen ? (
                <div id="title-acquisition-history" className="mt-3 space-y-4">
                  {titleTimeline.map((group) => (
                    <div key={group.year} className="flex gap-3">
                      <div className="w-12 shrink-0 pt-0.5 text-right">
                        <span className="text-xs font-bold text-brand-700 dark:text-brand-200">
                          {group.year}
                        </span>
                        <span className="mt-0.5 block text-xs font-semibold text-muted-foreground">
                          {group.items.length}회
                        </span>
                      </div>
                      <ul className="flex-1 space-y-2 border-l border-border pl-3">
                        {group.items.map((e) => (
                          <li
                            key={e.key}
                            className={cn(
                              "rounded-lg border px-3 py-2",
                              e.kind === "title"
                                ? "border-brand-300 dark:border-brand-700/50 bg-brand-50 dark:bg-brand-950/20"
                                : "border-border bg-card",
                            )}
                          >
                            <div className="flex flex-wrap items-center justify-between gap-2">
                              <span className="flex min-w-0 items-center gap-1.5">
                                <span
                                  className={cn(
                                    "shrink-0 rounded px-1.5 py-0.5 text-xs font-bold",
                                    e.kind === "title"
                                      ? "bg-brand-100 dark:bg-brand-900/40 text-brand-700 dark:text-brand-200"
                                      : "bg-surface-2 text-muted-foreground",
                                  )}
                                >
                                  {e.kind === "title"
                                    ? "벨트"
                                    : RESULT_LABEL[e.result ?? "pending"]}
                                </span>
                                <span className="truncate text-sm font-semibold text-foreground">
                                  {e.label}
                                </span>
                              </span>
                              <span className="text-xs font-medium text-muted-foreground">
                                {e.at}
                              </span>
                            </div>
                            {e.on ? (
                              <div className="mt-0.5 text-xs font-medium text-muted-foreground">
                                {e.on}
                              </div>
                            ) : null}
                          </li>
                        ))}
                      </ul>
                    </div>
                  ))}
                </div>
              ) : null}
            </div>
          </div>
        )}
      </section>

      <section className="border-t-2 border-foreground pt-3">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
          <div className="min-w-0">
            <h2 className="text-lg font-bold text-foreground sm:text-xl">요약</h2>
            <p className="mt-0.5 text-xs font-medium text-muted-foreground">
              승률은 (승 / (승+패)) 기준입니다. (무효/대기는 제외)
            </p>
          </div>

          <div className="text-xs font-semibold text-muted-foreground">
            승률{" "}
            <span className="text-foreground">
              {winRate(profile.summary.wins, profile.summary.losses)}
            </span>
          </div>
        </div>

        <div className="mt-3 grid grid-cols-3 gap-x-6 gap-y-4 sm:grid-cols-6">
          <div className="border-t border-border pt-2">
            <div className="text-xs font-medium text-muted-foreground">총</div>
            <div className="text-3xl font-bold tabular-nums text-foreground">
              {profile.summary.total}
            </div>
          </div>
          <div className="border-t border-border pt-2">
            <div className="text-xs font-medium text-chart-win">승</div>
            <div className="text-3xl font-bold tabular-nums text-chart-win">
              {profile.summary.wins}
            </div>
          </div>
          <div className="border-t border-border pt-2">
            <div className="text-xs font-medium text-live">패</div>
            <div className="text-3xl font-bold tabular-nums text-live">
              {profile.summary.losses}
            </div>
          </div>
          <div className="border-t border-border pt-2">
            <div className="text-xs font-medium text-muted-foreground">무효</div>
            <div className="text-3xl font-bold tabular-nums text-foreground">
              {profile.summary.noContest}
            </div>
          </div>
          <div className="border-t border-border pt-2">
            <div className="text-xs font-medium text-muted-foreground">대기</div>
            <div className="text-3xl font-bold tabular-nums text-foreground">
              {profile.summary.pending}
            </div>
          </div>
          <div className="border-t border-border pt-2">
            <div className="text-xs font-medium text-muted-foreground">챔피언 출전</div>
            <div className="text-3xl font-bold tabular-nums text-foreground">
              {profile.summary.championAppearances}
            </div>
          </div>
        </div>

        <div className="mt-3 grid grid-cols-2 gap-x-6 gap-y-4">
          <div className="border-t border-border pt-2">
            <div className="text-xs font-medium text-muted-foreground">Singles</div>
            <div className="text-3xl font-bold tabular-nums text-foreground">
              {profile.summary.singlesTotal}{" "}
              <span className="text-xs font-semibold text-muted-foreground">
                (필터 결과: {singles.length})
              </span>
            </div>
          </div>
          <div className="border-t border-border pt-2">
            <div className="text-xs font-medium text-muted-foreground">Multi</div>
            <div className="text-3xl font-bold tabular-nums text-foreground">
              {profile.summary.multiTotal}{" "}
              <span className="text-xs font-semibold text-muted-foreground">
                (필터 결과: {multi.length})
              </span>
            </div>
          </div>
        </div>
      </section>

      {/*
       * PLE별 성적 (Phase 2 §6). **데이터가 얇으면 컴포넌트가 스스로 안 그린다** —
       * 대회 하나짜리 막대는 성적이 아니라 장식이라 그 판단을 차트 쪽에 뒀다.
       */}
      <WrestlerFormChart matches={profile.matches} />

      <section className="border-t-2 border-foreground pt-3">
        <h2 className="text-lg font-bold text-foreground sm:text-xl">필터</h2>
        <div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-3">
          <input
            type="search"
            value={state.q}
            onChange={(e) => patchState({ q: e.target.value })}
            placeholder="검색 (PLE/경기/상대/키워드)"
            className={cn(
              "h-10 w-full rounded-lg border border-border bg-card px-3 text-sm text-foreground",
              "placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-brand-link/50",
            )}
          />
          <select
            value={state.result}
            onChange={(e) => patchState({ result: e.target.value as FilterResult })}
            className="h-10 w-full rounded-lg border border-border bg-card px-3 text-sm text-foreground"
          >
            <option value="all">결과: 전체</option>
            <option value="win">승</option>
            <option value="loss">패</option>
            <option value="no-contest">무효</option>
            <option value="pending">대기</option>
          </select>
          <select
            value={state.format}
            onChange={(e) => patchState({ format: e.target.value as FilterFormat })}
            className="h-10 w-full rounded-lg border border-border bg-card px-3 text-sm text-foreground"
          >
            <option value="all">타입: 전체</option>
            <option value="singles">Singles</option>
            <option value="multi">Multi</option>
          </select>
        </div>
      </section>

      <section className="border-t-2 border-foreground pt-3">
        <div className="mb-4">
          <h2 className="text-lg font-bold text-foreground sm:text-xl">경기 기록</h2>
          <p className="mt-0.5 text-xs font-medium text-muted-foreground">
            필터 결과 {filtered.length}건
          </p>
        </div>

        {filtered.length === 0 ? (
          <div className="py-8 text-center text-sm text-muted-foreground">
            표시할 기록이 없습니다.
          </div>
        ) : (
          <div className="space-y-6">
            {grouped.map((g) => (
              <div key={`${g.slug}:${g.pleLabel}`}>
                <div className="mb-3 flex items-center gap-2">
                  <span className="text-sm font-bold text-foreground">{g.pleLabel}</span>
                  <span className="rounded-md border border-border px-2 py-0.5 text-xs font-bold text-muted-foreground">
                    {g.slug}
                  </span>
                  <span className="text-xs font-medium text-muted-foreground">
                    {g.items.length}경기
                  </span>
                </div>
                <ul className="border-t border-border">
                  {g.items.map((m) => (
                    <MatchRecordCard
                      key={`${m.slug}:${m.matchKey}`}
                      match={m}
                      competitorName={profile.name}
                    />
                  ))}
                </ul>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
