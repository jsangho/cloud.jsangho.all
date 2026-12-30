"use client";

import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { Suspense, useEffect, useMemo, useState } from "react";
import { Loader2 } from "lucide-react";
import { PageHeader } from "@/components/page-header";
import { SectionHeading } from "@/components/section-heading";
import { WweArenaShell } from "@/components/wwe-arena-shell";
import { PhotoCredits, WrestlerAvatar } from "@/components/wrestler-photo";
import {
  fetchCompetitorNames,
  fetchCompetitorProfile,
  type CompetitorMatchRecord,
  type CompetitorProfile,
} from "@/lib/records-api";
import { fetchCompetitorTitleHistory, type TitleAcquisition } from "@/lib/title-history-api";
import { fetchWrestlerPageviews, type WrestlerPageviews } from "@/lib/data-center-api";
import { wrestlerPhoto } from "@/lib/wrestler-photos";
import { cn } from "@/lib/utils";

/** 한 선수 몫 — 셋 다 따로 실패할 수 있다(조회수·타이틀은 없는 선수가 많다). */
type Side = {
  profile: CompetitorProfile | null;
  titles: TitleAcquisition[];
  pageviews: WrestlerPageviews | null;
};

type CompareState =
  | { status: "idle" }
  | { status: "loading" }
  | { status: "ready"; a: Side; b: Side };

async function loadSide(name: string): Promise<Side> {
  const [profile, titles, pageviews] = await Promise.all([
    fetchCompetitorProfile(name),
    fetchCompetitorTitleHistory(name),
    fetchWrestlerPageviews(name),
  ]);
  return { profile, titles: titles?.acquisitions ?? [], pageviews };
}

/** 승률은 분모와 함께 — 무효·예정은 분모에서 뺀다(DESIGN §14). */
function winRate(profile: CompetitorProfile): string {
  const decided = profile.summary.wins + profile.summary.losses;
  if (decided === 0) return "—";
  return `${Math.round((profile.summary.wins / decided) * 100)}% (${profile.summary.wins}/${decided})`;
}

function others(match: CompetitorMatchRecord): string[] {
  return match.opponents ?? match.participants ?? [];
}

/**
 * 맞대결 — A 의 경기 중 B 가 같은 링에 선 경기. 다인전도 센다(같이 섰으면 맞붙은 것이다).
 * 누가 이겼는지는 그 경기의 승자 이름으로만 가른다 — 둘 다 아닌 사람이 이기면 「다른 승자」.
 */
function headToHead(a: CompetitorProfile, bName: string) {
  const matches = a.matches.filter((m) => others(m).includes(bName));
  let aWins = 0;
  let bWins = 0;
  let neither = 0;
  for (const m of matches) {
    if (m.result === "pending" || m.result === "no-contest") continue;
    if (m.result === "win") aWins += 1;
    else if (m.winnerName === bName) bWins += 1;
    else neither += 1;
  }
  return { matches, aWins, bWins, neither };
}

function NamePicker({
  value,
  names,
  label,
  onPick,
}: {
  value: string;
  names: string[];
  label: string;
  onPick: (name: string) => void;
}) {
  const [draft, setDraft] = useState(value);
  useEffect(() => setDraft(value), [value]);
  return (
    <label className="flex min-w-0 flex-1 flex-col gap-1 text-xs text-muted-foreground">
      {label}
      <input
        list="compare-names"
        value={draft}
        onChange={(e) => {
          setDraft(e.target.value);
          if (names.includes(e.target.value)) onPick(e.target.value);
        }}
        placeholder="선수 이름"
        className="h-9 rounded-lg border border-border bg-card px-3 text-sm text-foreground outline-none focus:ring-2 focus:ring-brand-link/40"
      />
    </label>
  );
}

/** 가운데 줄 하나 — 큰 쪽을 굵게. 비교가 안 되는 값(문자열)은 굵기를 주지 않는다. */
function Row({
  label,
  a,
  b,
  aValue,
  bValue,
}: {
  label: string;
  a: string;
  b: string;
  aValue?: number;
  bValue?: number;
}) {
  const aLead = aValue !== undefined && bValue !== undefined && aValue > bValue;
  const bLead = aValue !== undefined && bValue !== undefined && bValue > aValue;
  return (
    <div className="grid grid-cols-[1fr_auto_1fr] items-center gap-3 py-3">
      <span
        className={cn(
          "text-right text-lg tabular-nums sm:text-xl",
          aLead ? "font-bold text-foreground" : "text-muted-foreground",
        )}
      >
        {a}
      </span>
      <span className="w-24 text-center text-xs text-muted-foreground sm:w-32">{label}</span>
      <span
        className={cn(
          "text-lg tabular-nums sm:text-xl",
          bLead ? "font-bold text-foreground" : "text-muted-foreground",
        )}
      >
        {b}
      </span>
    </div>
  );
}

function Face({ name, align }: { name: string; align: "left" | "right" }) {
  return (
    <Link
      href={`/records/${encodeURIComponent(name)}`}
      className={cn(
        "group flex min-w-0 flex-col gap-3",
        align === "left" ? "items-end text-right" : "items-start text-left",
      )}
    >
      <WrestlerAvatar
        photo={wrestlerPhoto(name)}
        className="size-28 ring-4 ring-border sm:size-40"
      />
      <span className="max-w-full font-sport text-3xl leading-none text-foreground group-hover:underline sm:text-5xl">
        {name}
      </span>
    </Link>
  );
}

function CompareView({
  a,
  b,
}: {
  a: Side & { profile: CompetitorProfile };
  b: Side & { profile: CompetitorProfile };
}) {
  const h2h = useMemo(() => headToHead(a.profile, b.profile.name), [a.profile, b.profile.name]);
  const belts = (side: Side) => new Set(side.titles.map((t) => t.beltName)).size;
  const views = (side: Side) => side.pageviews?.weekTotal;

  return (
    <div className="flex flex-col gap-12">
      {/* 세부 페이지 히어로와 같은 다크 면 하나(DESIGN §2 넷째 예외). */}
      <section className="dark overflow-hidden rounded-2xl bg-card text-foreground">
        <div className="grid grid-cols-[1fr_auto_1fr] items-end gap-4 px-5 pt-8 sm:px-10">
          <Face name={a.profile.name} align="left" />
          <span className="pb-2 font-sport text-2xl text-muted-foreground sm:text-4xl">VS</span>
          <Face name={b.profile.name} align="right" />
        </div>
        <div className="mt-6 divide-y divide-border border-t border-border px-5 sm:px-10">
          <Row
            label="맞대결"
            a={`${h2h.aWins}승`}
            b={`${h2h.bWins}승`}
            aValue={h2h.aWins}
            bValue={h2h.bWins}
          />
          <Row
            label="PLE 전적"
            a={`${a.profile.summary.wins}승 ${a.profile.summary.losses}패`}
            b={`${b.profile.summary.wins}승 ${b.profile.summary.losses}패`}
            aValue={a.profile.summary.wins}
            bValue={b.profile.summary.wins}
          />
          <Row label="승률" a={winRate(a.profile)} b={winRate(b.profile)} />
          <Row
            label="타이틀 획득"
            a={`${a.titles.length}회`}
            b={`${b.titles.length}회`}
            aValue={a.titles.length}
            bValue={b.titles.length}
          />
          <Row
            label="든 벨트 종류"
            a={`${belts(a)}종`}
            b={`${belts(b)}종`}
            aValue={belts(a)}
            bValue={belts(b)}
          />
          <Row
            label="챔피언으로 출전"
            a={`${a.profile.summary.championAppearances}회`}
            b={`${b.profile.summary.championAppearances}회`}
            aValue={a.profile.summary.championAppearances}
            bValue={b.profile.summary.championAppearances}
          />
          <Row
            label="위키 조회수 (최근 주)"
            a={views(a) !== undefined ? views(a)!.toLocaleString("ko-KR") : "—"}
            b={views(b) !== undefined ? views(b)!.toLocaleString("ko-KR") : "—"}
            aValue={views(a)}
            bValue={views(b)}
          />
        </div>
      </section>

      <section aria-labelledby="h2h">
        <SectionHeading
          id="h2h"
          title="맞대결 기록"
          className="mb-4"
          action={
            <span className="text-sm tabular-nums text-muted-foreground">
              {h2h.matches.length}경기
              {h2h.neither > 0 && ` · 둘 다 못 이긴 경기 ${h2h.neither}`}
            </span>
          }
        />
        {h2h.matches.length === 0 ? (
          <p className="border-y border-border py-8 text-center text-sm text-muted-foreground">
            이 사이트가 기록한 PLE 에서 같은 링에 선 적이 없습니다.
          </p>
        ) : (
          <ul className="divide-y divide-border border-y border-border">
            {h2h.matches.map((m) => {
              const winner =
                m.result === "win" ? a.profile.name : m.result === "loss" ? m.winnerName : null;
              return (
                <li key={`${m.slug}:${m.matchKey}`} className="flex items-center gap-4 py-3">
                  <Link
                    href={`/results/${m.slug}`}
                    className="w-32 shrink-0 text-xs text-muted-foreground hover:underline sm:w-44"
                  >
                    <span className="block font-sport text-base leading-tight text-foreground">
                      {m.pleLabel}
                    </span>
                    {m.eventDate?.slice(0, 10).replaceAll("-", ".")}
                  </Link>
                  <span className="min-w-0 flex-1 text-sm text-foreground">{m.title}</span>
                  <span className="flex shrink-0 items-center gap-2 text-sm">
                    {m.result === "pending" ? (
                      <span className="text-muted-foreground">예정</span>
                    ) : m.result === "no-contest" ? (
                      <span className="text-muted-foreground">무효</span>
                    ) : winner ? (
                      <>
                        <span className="rounded-sm bg-chart-win px-1.5 text-xs font-bold text-white">
                          승
                        </span>
                        <WrestlerAvatar photo={wrestlerPhoto(winner)} className="size-7" />
                        <span className="font-semibold">{winner}</span>
                      </>
                    ) : (
                      <span className="text-muted-foreground">승자 기록 없음</span>
                    )}
                  </span>
                </li>
              );
            })}
          </ul>
        )}
      </section>

      <PhotoCredits
        items={[a.profile.name, b.profile.name].flatMap((name) => {
          const photo = wrestlerPhoto(name);
          return photo ? [{ name, photo }] : [];
        })}
      />
    </div>
  );
}

/**
 * 선수 비교 (2026-12-29) — 두 선수의 PLE 전적·타이틀·조회수와 맞대결 기록.
 *
 * 새 API 없이 선수 기록·타이틀 이력·조회수 세 엔드포인트를 두 번씩 부른다. 주소에
 * `?a=&b=` 를 남겨 그대로 공유할 수 있다.
 */
function ComparePage() {
  const params = useSearchParams();
  const router = useRouter();
  const aName = params.get("a")?.trim() ?? "";
  const bName = params.get("b")?.trim() ?? "";
  const [names, setNames] = useState<string[]>([]);
  const [state, setState] = useState<CompareState>({ status: "idle" });

  useEffect(() => {
    void fetchCompetitorNames().then(setNames);
  }, []);

  useEffect(() => {
    if (!aName || !bName || aName === bName) {
      setState({ status: "idle" });
      return;
    }
    let cancelled = false;
    setState({ status: "loading" });
    void Promise.all([loadSide(aName), loadSide(bName)]).then(([a, b]) => {
      if (!cancelled) setState({ status: "ready", a, b });
    });
    return () => {
      cancelled = true;
    };
  }, [aName, bName]);

  const pick = (key: "a" | "b", name: string) => {
    const next = new URLSearchParams(params.toString());
    next.set(key, name);
    router.replace(`/records/compare?${next.toString()}`);
  };

  return (
    <div className="mx-auto w-full max-w-5xl px-4 py-8 sm:py-10">
      <nav className="mb-4">
        <Link
          href="/data-center/wrestlers"
          className="text-sm text-muted-foreground transition-colors hover:text-foreground"
        >
          ← 선수 목록
        </Link>
      </nav>
      <PageHeader title="선수 비교" description="두 선수의 PLE 전적·타이틀·맞대결." />

      <datalist id="compare-names">
        {names.map((name) => (
          <option key={name} value={name} />
        ))}
      </datalist>
      <div className="mb-10 flex flex-col gap-3 sm:flex-row">
        <NamePicker label="왼쪽" value={aName} names={names} onPick={(n) => pick("a", n)} />
        <NamePicker label="오른쪽" value={bName} names={names} onPick={(n) => pick("b", n)} />
      </div>

      {state.status === "loading" && (
        <div className="flex items-center justify-center gap-2 border-y border-border py-10 text-sm text-muted-foreground">
          <Loader2 className="h-4 w-4 animate-spin" />
          불러오는 중…
        </div>
      )}
      {state.status === "idle" && (
        <p className="border-y border-border py-10 text-center text-sm text-muted-foreground">
          {aName && aName === bName
            ? "서로 다른 두 선수를 고르세요."
            : "비교할 두 선수를 고르세요."}
        </p>
      )}
      {state.status === "ready" &&
        (state.a.profile && state.b.profile ? (
          <CompareView
            a={{ ...state.a, profile: state.a.profile }}
            b={{ ...state.b, profile: state.b.profile }}
          />
        ) : (
          <p className="border-y border-border py-10 text-center text-sm text-muted-foreground">
            {[!state.a.profile && aName, !state.b.profile && bName].filter(Boolean).join(", ")} 의
            기록을 찾을 수 없습니다.
          </p>
        ))}
    </div>
  );
}

export default function Page() {
  return (
    <WweArenaShell>
      <Suspense>
        <ComparePage />
      </Suspense>
    </WweArenaShell>
  );
}
