"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ChevronRight } from "lucide-react";
import {
  fetchWrestlerPleYearMatches,
  type PleCareerRecord,
  type PleMatchPerson,
  type PleYearMatch,
  type PleYearMatches,
  type PleYearRecord,
} from "@/lib/data-center-api";
import { SectionHeading } from "@/components/section-heading";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from "@/components/ui/dialog";

/**
 * 선수 상세의 역대 PLE 연도별 전적 (2026-12-30).
 *
 * 위키백과 대회 결과표에서 센 값이다. **최근 해가 위**다 — 지금 선수를 보러 온 사람이
 * 먼저 읽는 것은 올해다. PLE에 나오지 않은 해는 행이 없다(0승 0패를 만들지 않는다).
 *
 * **연도를 누르면 그해 경기가 팝업으로 뜬다** (2026-12-30 사용자 — 「누구랑 붙었는지」).
 * 표는 폭을 좁히고 승·패·무를 한 칸(`6승 0패`)으로 묶었다 — 넓은 화면에서 숫자 칸 다섯이
 * 끝까지 흩어져 한 줄로 읽히지 않았다.
 *
 * 승률 막대는 **승률 한 값만** 그린다. 경기 수가 적은 해(1~2경기)의 100%가 막대로
 * 부풀어 보이지 않게, 옆에 전적을 함께 적는다.
 */
function rate(r: PleYearRecord): string {
  return r.winRate === null ? "—" : `${Math.round(r.winRate * 100)}%`;
}

function tally(r: PleYearRecord): string {
  return `${r.wins}승 ${r.losses}패${r.draws ? ` ${r.draws}무` : ""}`;
}

export function PleYearRecordTable({ record }: { record: PleCareerRecord }) {
  const years = [...record.years].reverse();
  const { total } = record;
  const [openYear, setOpenYear] = useState<PleYearRecord | null>(null);

  return (
    <section aria-label="연도별 PLE 전적">
      <SectionHeading
        title="연도별 PLE 전적"
        action={
          <span className="text-sm tabular-nums text-muted-foreground">
            {record.years[0].year}–{record.years[record.years.length - 1].year}
          </span>
        }
        className="mb-4"
      />
      <div className="max-w-2xl">
        <table className="w-full text-sm tabular-nums">
          <thead>
            <tr className="border-b border-border text-xs text-muted-foreground">
              <th className="py-2 pr-6 text-left font-medium">연도</th>
              <th className="py-2 pr-6 text-left font-medium">전적</th>
              <th className="w-full py-2 text-left font-medium">승률</th>
              <th className="py-2">
                <span className="sr-only">경기 보기</span>
              </th>
            </tr>
          </thead>
          <tbody>
            {years.map((y) => (
              <tr
                key={y.year}
                onClick={() => setOpenYear(y)}
                className="cursor-pointer border-b border-border/60 transition-colors hover:bg-card"
              >
                <td className="py-2 pr-6">
                  {/* 키보드로도 열리게 행 대신 버튼이 초점을 받는다. */}
                  <button
                    type="button"
                    onClick={(event) => {
                      event.stopPropagation();
                      setOpenYear(y);
                    }}
                    className="font-semibold text-foreground underline-offset-4 hover:underline"
                    aria-label={`${y.year}년 PLE 경기 보기`}
                  >
                    {y.year}
                  </button>
                </td>
                <td className="whitespace-nowrap py-2 pr-6 text-foreground">{tally(y)}</td>
                <td className="py-2">
                  <span className="flex items-center gap-2">
                    <span className="h-1.5 w-full max-w-48 overflow-hidden rounded-full bg-surface-2">
                      <span
                        className="block h-full rounded-full bg-data-400"
                        style={{ width: `${(y.winRate ?? 0) * 100}%` }}
                      />
                    </span>
                    <span className="w-10 shrink-0 text-right font-semibold text-foreground">
                      {rate(y)}
                    </span>
                  </span>
                </td>
                <td className="py-2 pl-2 text-muted-foreground">
                  <ChevronRight aria-hidden className="size-4" />
                </td>
              </tr>
            ))}
          </tbody>
          <tfoot>
            <tr className="font-semibold text-foreground">
              <td className="py-2 pr-6">통산</td>
              <td className="whitespace-nowrap py-2 pr-6">{tally(total)}</td>
              <td className="py-2" colSpan={2}>
                {rate(total)}
                <span className="ml-2 text-xs font-normal text-muted-foreground">
                  {total.wins + total.losses + total.draws}경기
                </span>
              </td>
            </tr>
          </tfoot>
        </table>
      </div>
      <p className="mt-2 text-xs text-muted-foreground">
        연도를 누르면 그해 경기가 열립니다 · 영문 위키백과 대회 결과표 기준 · 다크 매치와
        로열럼블·배틀로열(진 사람이 표에 다 적히지 않는 경기)은 세지 않습니다 · 무승부·무효는
        승률에서 뺍니다.
      </p>

      <YearMatchesDialog name={record.name} year={openYear} onClose={() => setOpenYear(null)} />
    </section>
  );
}

/** 받은 해와 그 결과를 한 덩어리로 — 다른 해를 열었을 때 옛 목록이 비치지 않게. */
type Loaded = { year: number; data: PleYearMatches | null };

type YearMatchesDialogProps = {
  name: string;
  year: PleYearRecord | null;
  onClose: () => void;
};

function YearMatchesDialog({ name, year, onClose }: YearMatchesDialogProps) {
  const [loaded, setLoaded] = useState<Loaded | null>(null);
  const wanted = year?.year ?? null;

  useEffect(() => {
    if (wanted === null) return;
    let cancelled = false;
    void fetchWrestlerPleYearMatches(name, wanted).then((data) => {
      if (!cancelled) setLoaded({ year: wanted, data });
    });
    return () => {
      cancelled = true;
    };
  }, [name, wanted]);

  const current = loaded && loaded.year === wanted ? loaded : null;

  return (
    <Dialog open={year !== null} onOpenChange={(open) => !open && onClose()}>
      <DialogContent className="max-h-[min(85dvh,760px)] overflow-y-auto bg-card sm:max-w-xl">
        {year && (
          <>
            <DialogHeader>
              <DialogTitle>
                {name} · {year.year}년 PLE
              </DialogTitle>
              <DialogDescription className="tabular-nums">
                {tally(year)} · 승률 {rate(year)}
              </DialogDescription>
            </DialogHeader>
            {!current ? (
              <p className="py-6 text-center text-sm text-muted-foreground">불러오는 중…</p>
            ) : !current.data ? (
              <p className="py-6 text-center text-sm text-muted-foreground">
                경기 목록을 불러오지 못했습니다.
              </p>
            ) : (
              <ol className="flex flex-col">
                {current.data.matches.map((match, index) => (
                  <MatchRow key={`${match.eventTitle}-${index}`} self={name} match={match} />
                ))}
              </ol>
            )}
          </>
        )}
      </DialogContent>
    </Dialog>
  );
}

/** 결과 배지 — 색만으로 말하지 않게 글자(승·패·무)를 함께 단다 (DESIGN.md §2 적중/실패). */
const OUTCOME = {
  win: { label: "승", className: "bg-chart-win/10 text-chart-win" },
  loss: { label: "패", className: "bg-live/10 text-live" },
  draw: { label: "무", className: "bg-surface-2 text-muted-foreground" },
} as const;

/** `SummerSlam (2024)` → `SummerSlam`. 해는 팝업 제목이 말한다. */
function eventLabel(title: string): string {
  return title.replace(/\s*\([^()]*\)$/, "");
}

function MatchRow({ self, match }: { self: string; match: PleYearMatch }) {
  const outcome = OUTCOME[match.outcome];
  return (
    <li className="border-b border-border py-3 last:border-b-0">
      <div className="flex items-center gap-2">
        <span className={`rounded-sm px-1.5 text-xs font-bold ${outcome.className}`}>
          {outcome.label}
        </span>
        <span className="text-sm font-semibold text-foreground">
          {eventLabel(match.eventTitle)}
        </span>
      </div>
      {match.drawn.length > 0 ? (
        <Side label="출전" people={match.drawn} self={self} />
      ) : (
        <>
          <Side label="이긴 쪽" people={match.winners} self={self} />
          <Side label="진 쪽" people={match.losers} self={self} />
        </>
      )}
    </li>
  );
}

type SideProps = { label: string; people: PleMatchPerson[]; self: string };

function Side({ label, people, self }: SideProps) {
  if (people.length === 0) return null;
  return (
    <p className="mt-1 flex gap-2 text-sm">
      <span className="w-12 shrink-0 text-xs leading-5 text-muted-foreground">{label}</span>
      <span className="min-w-0 text-foreground">
        {people.map((p, i) => (
          <span key={`${p.name}-${i}`}>
            {i > 0 && <span className="text-muted-foreground">, </span>}
            {p.wrestlerName === self ? (
              <strong>{p.name}</strong>
            ) : p.wrestlerName ? (
              <Link
                href={`/records/${encodeURIComponent(p.wrestlerName)}`}
                className="text-brand-link underline-offset-4 hover:underline"
              >
                {p.name}
              </Link>
            ) : (
              p.name
            )}
          </span>
        ))}
      </span>
    </p>
  );
}
