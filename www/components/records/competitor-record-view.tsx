"use client";

import Link from "next/link";
import { TrainedBy } from "@/components/records/trained-by";
import { useMemo, useState } from "react";
import { ChevronDown, Search } from "lucide-react";
import { PhotoCredits, WrestlerAvatar } from "@/components/wrestler-photo";
import { SectionHeading } from "@/components/section-heading";
import { PleYearRecordTable } from "@/components/records/ple-year-record";
import type { PleCareerRecord } from "@/lib/data-center-api";
import { WrestlerWikiIntro } from "@/components/records/wrestler-wiki-intro";
import { PleLogoPlate } from "@/components/wwe-logos";
import { cn } from "@/lib/utils";
import { resolveCompetitorInfo } from "@/lib/wrestler-info";
import { wrestlerPhoto } from "@/lib/wrestler-photos";
import { beltImage } from "@/lib/wwe-assets";
import type { CompetitorProfile, CompetitorMatchRecord } from "@/lib/records-api";
import type { TitleAcquisition } from "@/lib/title-history-api";
import { formatChampionshipDate } from "@/lib/wwe-current-champions";

/**
 * 선수 기록 상세 (2026-12-29 재구성 — 사용자 「세부 페이지가 아직 AI 티가 난다」).
 *
 * 걷어 낸 것: 구역마다 붙던 회색 설명 문장, 같은 숫자를 두 번 세우던 타일 줄, 대회 하나에
 * 막대 하나뿐이던 PLE별 차트, 경기마다 달리던 형식·슬러그 칩. 그 자리를 **사진·벨트 사진·
 * 대회 로고**가 맡고, 경기는 한 줄로 눕힌다. 숫자는 그대로다 — 새로 지어낸 값은 없다.
 */

type Result = CompetitorMatchRecord["result"];

/** 커리어 연대표 한 칸. 타이틀 획득과 PLE 경기를 같은 모양으로 눕혀 한 줄에 섞는다. */
type CareerEntry = {
  kind: "title" | "match";
  on: string | null;
  label: string;
  at: string;
  result?: Result;
  key: string;
};

type FilterResult = "all" | Result;
type FilterFormat = "all" | "singles" | "multi";

type CompetitorRecordViewState = {
  q: string;
  result: FilterResult;
  format: FilterFormat;
  timelineOpen: boolean;
};

const initialState: CompetitorRecordViewState = {
  q: "",
  result: "all",
  format: "all",
  timelineOpen: false,
};

const RESULT_LABEL: Record<Result, string> = {
  win: "승",
  loss: "패",
  "no-contest": "무효",
  pending: "예정",
};

/** 다인전 상대를 몇 명까지 얼굴로 세울지 — 럼블 30명을 다 늘어놓지 않는다. */
const MAX_FACES = 4;

function groupByPle(matches: CompetitorMatchRecord[]) {
  const map = new Map<string, CompetitorMatchRecord[]>();
  for (const m of matches) {
    const key = `${m.slug}::${m.pleLabel}`;
    map.set(key, [...(map.get(key) ?? []), m]);
  }
  return Array.from(map.entries()).map(([key, items]) => {
    const [slug, pleLabel] = key.split("::") as [string, string];
    return { slug, pleLabel, date: items[0]?.eventDate ?? null, items };
  });
}

function isTitleMatchTitle(title: string): boolean {
  const t = title.toLowerCase();
  if (t.includes("money in the bank") && t.includes("ladder")) return false;
  return /championship|챔피언십/i.test(title);
}

/** 승패 표시 — 색만으로 말하지 않게 글자를 함께 둔다(DESIGN §2 적중/실패 짝의 조건). */
function ResultMark({ result }: { result: Result }) {
  return (
    <span
      className={cn(
        "flex size-10 shrink-0 items-center justify-center rounded-md text-sm font-bold",
        result === "win" && "bg-chart-win text-white",
        result === "loss" && "bg-live text-white",
        (result === "pending" || result === "no-contest") &&
          "border border-border text-muted-foreground",
      )}
    >
      {RESULT_LABEL[result]}
    </span>
  );
}

function Tape({ label, value }: { label: string; value: string }) {
  return (
    <div className="px-5 py-4 sm:px-8">
      <p className="text-xs text-muted-foreground">{label}</p>
      <p className="mt-1 text-base font-semibold tabular-nums">{value}</p>
    </div>
  );
}

function Hero({
  profile,
  beltCounts,
  career,
}: {
  profile: CompetitorProfile;
  career: PleCareerRecord | null;
  beltCounts: [string, number][];
}) {
  const info = resolveCompetitorInfo(profile.name);
  const members = info.members.map((m) => m.ringName).filter(Boolean);
  const photo = wrestlerPhoto(profile.name);
  const { championAppearances } = profile.summary;
  // 통산 기록이 있으면 그것을, 없으면 이 사이트가 다룬 경기를 센다 — 라벨이 출처를 말한다.
  const wins = career ? career.total.wins : profile.summary.wins;
  const losses = career ? career.total.losses : profile.summary.losses;
  const noContest = career ? career.total.draws : profile.summary.noContest;
  const decided = wins + losses;

  const tape = [
    profile.realName && { label: "본명", value: profile.realName },
    profile.birthDate && {
      label: "생년월일",
      value: formatChampionshipDate(profile.birthDate),
    },
    profile.heightCm && { label: "키", value: `${profile.heightCm}cm` },
    profile.weightKg && { label: "몸무게", value: `${profile.weightKg}kg` },
  ].filter((x): x is { label: string; value: string } => Boolean(x));

  return (
    /* 선수 사진·벨트 사진이 주인공인 면이라 어둡게 둔다(DESIGN §2 구역 예외 — 세부 페이지 히어로). */
    <section className="overflow-hidden rounded-2xl bg-card text-foreground">
      <div className="flex flex-col gap-6 p-6 sm:flex-row sm:items-center sm:gap-10 sm:p-10">
        {photo && (
          <WrestlerAvatar
            photo={photo}
            className="size-44 shrink-0 ring-4 ring-border sm:size-60"
          />
        )}
        <div className="min-w-0">
          {members.length > 1 && (
            <p className="text-sm text-muted-foreground">
              {info.kindLabel} · {members.join(" · ")}
            </p>
          )}
          <h1 className="font-sport mt-1 text-6xl leading-[0.9] sm:text-8xl">{info.ringName}</h1>

          <p className="mt-6 text-xs text-muted-foreground">
            {career ? "PLE 통산 전적 · 위키백과 결과표 기준" : "KAYFABE가 다룬 PLE 경기 전적"}
          </p>
          <div className="mt-1 flex flex-wrap items-end gap-x-10 gap-y-4">
            <p className="text-5xl font-bold tabular-nums leading-none sm:text-6xl">
              {wins}
              <span className="ml-1 text-xl font-semibold text-muted-foreground">승</span>
              <span className="ml-3">{losses}</span>
              <span className="ml-1 text-xl font-semibold text-muted-foreground">패</span>
              {noContest > 0 && (
                <>
                  <span className="ml-3">{noContest}</span>
                  <span className="ml-1 text-xl font-semibold text-muted-foreground">
                    {career ? "무·무효" : "무효"}
                  </span>
                </>
              )}
            </p>
            {decided > 0 && (
              <p className="text-sm text-muted-foreground">
                승률{" "}
                <span className="text-2xl font-bold tabular-nums text-foreground">
                  {Math.round((wins / decided) * 100)}%
                </span>{" "}
                <span className="tabular-nums">
                  ({wins}/{decided})
                </span>
              </p>
            )}
            {championAppearances > 0 && (
              <p className="text-sm text-muted-foreground">
                챔피언으로 출전{" "}
                <span className="text-2xl font-bold tabular-nums text-foreground">
                  {championAppearances}
                </span>
              </p>
            )}
          </div>
        </div>
      </div>

      {tape.length > 0 && (
        <div className="grid grid-cols-2 divide-x divide-border border-t border-border sm:grid-cols-4">
          {tape.map((t) => (
            <Tape key={t.label} label={t.label} value={t.value} />
          ))}
        </div>
      )}

      <TrainedBy name={profile.name} className="border-t border-border px-5 py-3 sm:px-8" />

      {beltCounts.length > 0 && (
        <ul className="flex flex-wrap gap-x-8 gap-y-4 border-t border-border px-5 py-5 sm:px-8">
          {beltCounts.map(([belt, count]) => {
            const image = beltImage(belt, "row");
            return (
              <li key={belt} className="flex items-center gap-3">
                {image && (
                  // eslint-disable-next-line @next/next/no-img-element -- 정적 벨트 사진, images.unoptimized 설정
                  <img src={image} alt="" aria-hidden className="h-9 w-auto" />
                )}
                <span className="text-sm">
                  <Link
                    href={`/data-center/championships/${encodeURIComponent(belt)}`}
                    className="underline-offset-4 hover:underline"
                  >
                    {belt}
                  </Link>
                  <span className="ml-1.5 font-bold tabular-nums text-brand-link">×{count}</span>
                </span>
              </li>
            );
          })}
        </ul>
      )}
    </section>
  );
}

function MatchRow({ match }: { match: CompetitorMatchRecord }) {
  const opponents = match.opponents ?? [];
  const faces = opponents.slice(0, MAX_FACES);
  const rest = opponents.length - faces.length;

  return (
    <li className="flex items-center gap-4 border-b border-border py-3.5">
      <ResultMark result={match.result} />
      <div className="min-w-0 flex-1">
        <p className="font-semibold leading-snug text-foreground">
          {match.title}
          {isTitleMatchTitle(match.title) && (
            <span className="ml-2 text-xs font-semibold text-brand-link">
              {match.wasChampion ? "방어전" : "타이틀전"}
            </span>
          )}
        </p>
        {opponents.length > 0 && (
          <div className="mt-1.5 flex min-w-0 items-center gap-2 text-sm text-muted-foreground">
            <span className="shrink-0 text-xs">vs</span>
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
              {faces.join(", ")}
              {rest > 0 && ` 외 ${rest}명`}
            </span>
          </div>
        )}
        {match.result === "loss" && match.winnerName && (
          <p className="mt-1 text-xs text-muted-foreground">승자 {match.winnerName}</p>
        )}
      </div>
    </li>
  );
}

function Chip({
  active,
  onClick,
  children,
}: {
  active: boolean;
  onClick: () => void;
  children: React.ReactNode;
}) {
  return (
    <button
      type="button"
      onClick={onClick}
      aria-pressed={active}
      className={cn(
        "inline-flex h-8 items-center rounded-full border px-3.5 text-sm font-medium tabular-nums transition-colors",
        active
          ? "border-foreground bg-foreground text-background"
          : "border-border bg-card text-muted-foreground hover:bg-card-2 hover:text-foreground",
      )}
    >
      {children}
    </button>
  );
}

export function CompetitorRecordView({
  profile,
  titleHistory = [],
  career = null,
}: {
  profile: CompetitorProfile;
  titleHistory?: TitleAcquisition[];
  /** 역대 PLE 통산 전적. 있으면 히어로 숫자가 이것이다 — 목록 카드와 같은 값. */
  career?: PleCareerRecord | null;
}) {
  const [state, setState] = useState<CompetitorRecordViewState>(initialState);
  const patchState = (patch: Partial<CompetitorRecordViewState>) =>
    setState((prev) => ({ ...prev, ...patch }));

  const beltCounts = useMemo(() => {
    const map = new Map<string, number>();
    for (const h of titleHistory) map.set(h.beltName, (map.get(h.beltName) ?? 0) + 1);
    return Array.from(map.entries()).sort((a, b) => b[1] - a[1]);
  }, [titleHistory]);

  /**
   * 커리어 연대표 — **타이틀 획득과 PLE 경기를 한 줄로 합친다.** 타이틀만으로는 대부분이
   * 빈칸이라서다(현 로스터 169명 중 타이틀 이력 66명 · 2026-10-20 실측). 날짜가 없는
   * 항목은 맨 뒤 `미상` 묶음으로 보낸다 — 추측해 끼우면 연대표가 거짓 순서를 말한다.
   * 같은 날에 둘이 겹치면 타이틀을 먼저 놓는다.
   */
  const timeline = useMemo(() => {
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
      return a.on < b.on ? 1 : -1;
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

  const filtered = useMemo(() => {
    const q = state.q.trim().toLowerCase();
    return profile.matches.filter((m) => {
      if (state.result !== "all" && m.result !== state.result) return false;
      if (state.format !== "all" && m.format !== state.format) return false;
      if (!q) return true;
      return [m.pleLabel, m.title, ...(m.opponents ?? []), ...(m.participants ?? [])]
        .join(" ")
        .toLowerCase()
        .includes(q);
    });
  }, [profile.matches, state.format, state.q, state.result]);

  const grouped = useMemo(() => groupByPle(filtered), [filtered]);
  const { summary } = profile;

  const resultChips: { value: FilterResult; label: string; count: number }[] = [
    { value: "all", label: "전체", count: summary.total },
    { value: "win", label: "승", count: summary.wins },
    { value: "loss", label: "패", count: summary.losses },
    { value: "no-contest", label: "무효", count: summary.noContest },
    { value: "pending", label: "예정", count: summary.pending },
  ];
  const formatChips: { value: FilterFormat; label: string; count: number }[] = [
    { value: "singles", label: "싱글", count: summary.singlesTotal },
    { value: "multi", label: "다인·태그", count: summary.multiTotal },
  ];

  const photo = wrestlerPhoto(profile.name);
  const credited = [
    ...new Set([
      profile.name,
      ...profile.matches.flatMap((m) => (m.opponents ?? []).slice(0, MAX_FACES)),
    ]),
  ].flatMap((name) => {
    const p = wrestlerPhoto(name);
    return p ? [{ name, photo: p }] : [];
  });

  return (
    <div className="flex flex-col gap-14">
      <Hero profile={profile} beltCounts={beltCounts} career={career} />

      <WrestlerWikiIntro name={profile.name} />

      {career && <PleYearRecordTable record={career} />}

      <section aria-label="경기 기록">
        <SectionHeading
          action={
            <span className="text-sm tabular-nums text-muted-foreground">{`${filtered.length}경기`}</span>
          }
          title={career ? "KAYFABE가 다룬 경기" : "경기 기록"}
          className="mb-4"
        />

        <div className="mb-2 flex flex-wrap items-center gap-2">
          {resultChips
            .filter((c) => c.value === "all" || c.count > 0)
            .map((c) => (
              <Chip
                key={c.value}
                active={state.result === c.value}
                onClick={() => patchState({ result: c.value })}
              >
                {c.label} {c.count}
              </Chip>
            ))}
          <span className="mx-1 h-5 w-px bg-border" aria-hidden />
          {formatChips
            .filter((c) => c.count > 0)
            .map((c) => (
              <Chip
                key={c.value}
                active={state.format === c.value}
                onClick={() => patchState({ format: state.format === c.value ? "all" : c.value })}
              >
                {c.label} {c.count}
              </Chip>
            ))}
          <label className="relative ml-auto w-full sm:w-56">
            <span className="sr-only">경기 검색</span>
            <Search
              className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground"
              aria-hidden
            />
            <input
              type="search"
              value={state.q}
              onChange={(e) => patchState({ q: e.target.value })}
              placeholder="대회·상대 검색"
              className="h-8 w-full rounded-full border border-border bg-card pl-9 pr-3 text-sm text-foreground placeholder:text-muted-foreground focus:outline-none focus:ring-2 focus:ring-brand-link/50"
            />
          </label>
        </div>

        {filtered.length === 0 ? (
          <p className="py-10 text-center text-sm text-muted-foreground">
            조건에 맞는 경기가 없습니다.
          </p>
        ) : (
          grouped.map((g) => (
            <div key={`${g.slug}:${g.pleLabel}`} className="mt-6">
              <Link
                href={`/results/${encodeURIComponent(g.slug)}`}
                className="group flex items-center gap-3 border-b border-foreground/70 pb-2"
              >
                <PleLogoPlate slug={g.slug} className="h-9 w-20 px-2 py-1" imgClassName="h-6" />
                <span className="font-sport text-xl leading-none text-foreground group-hover:underline">
                  {g.pleLabel}
                </span>
                {g.date && (
                  <span className="ml-auto text-xs tabular-nums text-muted-foreground">
                    {g.date.replaceAll("-", ".")}
                  </span>
                )}
              </Link>
              <ul>
                {g.items.map((m) => (
                  <MatchRow key={`${m.slug}:${m.matchKey}`} match={m} />
                ))}
              </ul>
            </div>
          ))
        )}
      </section>

      {timeline.length > 0 && (
        <section aria-label="커리어 연대표">
          <SectionHeading title="커리어" className="mb-4" />
          <ol className={cn("relative", !state.timelineOpen && "max-h-96 overflow-hidden")}>
            {timeline.map((group) => (
              <li key={group.year} className="flex gap-5 pb-5">
                <span className="font-sport w-14 shrink-0 text-2xl leading-none text-muted-foreground">
                  {group.year}
                </span>
                <ul className="flex-1 border-l border-border pl-5">
                  {group.items.map((e) => (
                    <li key={e.key} className="flex items-baseline gap-3 py-1.5">
                      <span
                        className={cn(
                          "w-8 shrink-0 text-xs font-bold",
                          e.kind === "title"
                            ? "text-brand-link"
                            : e.result === "win"
                              ? "text-chart-win"
                              : e.result === "loss"
                                ? "text-live"
                                : "text-muted-foreground",
                        )}
                      >
                        {e.kind === "title" ? "벨트" : RESULT_LABEL[e.result ?? "pending"]}
                      </span>
                      <span
                        className={cn(
                          "min-w-0 flex-1 text-sm",
                          e.kind === "title" ? "font-semibold text-foreground" : "text-foreground",
                        )}
                      >
                        {e.label}
                      </span>
                      <span className="hidden shrink-0 text-xs text-muted-foreground sm:inline">
                        {e.at}
                      </span>
                    </li>
                  ))}
                </ul>
              </li>
            ))}
            {!state.timelineOpen && (
              <div className="pointer-events-none absolute inset-x-0 bottom-0 h-20 bg-gradient-to-t from-background" />
            )}
          </ol>
          <button
            type="button"
            onClick={() => patchState({ timelineOpen: !state.timelineOpen })}
            aria-expanded={state.timelineOpen}
            className="mt-2 inline-flex items-center gap-1 text-sm font-semibold text-brand-link"
          >
            {state.timelineOpen ? "접기" : "전부 보기"}
            <ChevronDown
              className={cn("size-4 transition-transform", state.timelineOpen && "rotate-180")}
              aria-hidden
            />
          </button>
        </section>
      )}

      {photo && <PhotoCredits items={credited} className="leading-relaxed" />}
    </div>
  );
}
