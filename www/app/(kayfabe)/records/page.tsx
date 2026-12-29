"use client";

import Link from "next/link";
import { useEffect, useMemo, useState } from "react";
import { Loader2, Search } from "lucide-react";
import { ChampionBeltBadges } from "@/components/records/champion-belt-badges";
import { PageHeader } from "@/components/page-header";
import { RecordsSubnav } from "@/components/records/records-subnav";
import { WweArenaShell } from "@/components/wwe-arena-shell";
import { PhotoCredits, WrestlerAvatar } from "@/components/wrestler-photo";
import { fetchChampionshipBoard } from "@/lib/championship-api";
import { fetchWrestlerBrands } from "@/lib/data-center-api";
import { fetchCompetitorNames } from "@/lib/records-api";
import { cn } from "@/lib/utils";
import { wrestlerPhoto } from "@/lib/wrestler-photos";
import { buildChampionBeltMap, type ChampionBeltInfo } from "@/lib/wwe-current-champions";

type RecordsPageState = {
  query: string;
  names: string[];
  loading: boolean;
  championMap: Map<string, ChampionBeltInfo[]>;
  /** 선수 명부 — 이름 → 브랜드. 여기 없는 이름은 목록에서 뺀다(2026-12-29 사용자). */
  brandMap: Map<string, string | null>;
  /** 명부에 있는 브랜드 — 필터 칩 순서. */
  brands: string[];
  /** 고른 브랜드. `""` 은 전체. */
  brand: string;
};

const initialState: RecordsPageState = {
  query: "",
  names: [],
  loading: true,
  championMap: new Map(),
  brandMap: new Map(),
  brands: [],
  brand: "",
};

export default function RecordsPage() {
  const [state, setState] = useState<RecordsPageState>(initialState);
  const patchState = (patch: Partial<RecordsPageState>) =>
    setState((prev) => ({ ...prev, ...patch }));

  useEffect(() => {
    let cancelled = false;
    const timer = setTimeout(
      async () => {
        patchState({ loading: true });
        const names = await fetchCompetitorNames(state.query);
        if (!cancelled) patchState({ names, loading: false });
      },
      state.query ? 250 : 0,
    );

    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [state.query]);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      const board = await fetchChampionshipBoard();
      if (cancelled || !board) return;
      patchState({ championMap: buildChampionBeltMap(board.brands) });
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      const result = await fetchWrestlerBrands();
      if (cancelled || !result) return;
      patchState({ brandMap: result.byName, brands: result.brands });
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  // 명부에 없는 선수(은퇴·외부 출전 등)는 뺀다. 명부를 못 받았으면 거르지 않는다 —
  // 그때 목록이 통째로 비는 것보다 낫다.
  const visibleNames = state.names.filter((name) => {
    if (state.brandMap.size === 0) return true;
    if (!state.brandMap.has(name)) return false;
    return !state.brand || state.brandMap.get(name) === state.brand;
  });

  const credited = visibleNames.flatMap((name) => {
    const photo = wrestlerPhoto(name);
    return photo ? [{ name, photo }] : [];
  });

  const emptyMessage = useMemo(() => {
    if (state.loading) return null;
    if (state.query.trim()) return "검색 결과가 없습니다.";
    return "동기화된 PLE 카드에 출전 선수가 없습니다.";
  }, [state.loading, state.query]);

  return (
    <WweArenaShell>
      <div className="mx-auto w-full max-w-6xl px-4 py-8 sm:py-10">
        <PageHeader
          title="기록"
          description="PLE 출전 선수 목록에서 선택하면 승패 기록을 확인할 수 있습니다."
          className="mb-4"
        />

        <RecordsSubnav active="players" />

        <section className="mb-6">
          <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
            <p className="text-sm text-muted-foreground">
              <span className="font-semibold tabular-nums text-foreground">
                {state.loading ? "—" : visibleNames.length}
              </span>
              명
            </p>
            <label className="sr-only" htmlFor="records-search">
              선수 검색
            </label>
            <div className="relative w-full sm:max-w-sm">
              <Search
                className="pointer-events-none absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-stone-500"
                aria-hidden
              />
              <input
                id="records-search"
                type="search"
                value={state.query}
                onChange={(e) => patchState({ query: e.target.value })}
                placeholder="이름으로 검색"
                className={cn(
                  "h-10 w-full rounded-lg border border-border bg-card pl-9 pr-3 text-sm text-foreground",
                  "placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-brand-link/50",
                )}
              />
            </div>
          </div>
        </section>

        {state.brands.length > 0 && (
          <div className="-mx-4 mb-4 overflow-x-auto px-4 pb-1">
            <ul className="flex min-w-max items-center gap-1.5" aria-label="브랜드 필터">
              {[
                { value: "", label: "전체" },
                ...state.brands.map((b) => ({ value: b, label: b })),
              ].map((chip) => (
                <li key={chip.value}>
                  <button
                    type="button"
                    onClick={() => patchState({ brand: chip.value })}
                    aria-pressed={state.brand === chip.value}
                    className={cn(
                      "inline-flex h-8 items-center rounded-full border px-3.5 text-sm font-medium transition-colors",
                      state.brand === chip.value
                        ? "border-foreground bg-foreground text-background"
                        : "border-border bg-card text-muted-foreground hover:bg-card-2 hover:text-foreground",
                    )}
                  >
                    {chip.label}
                  </button>
                </li>
              ))}
            </ul>
          </div>
        )}

        <section aria-label="선수 목록">
          {state.loading ? (
            <div className="flex items-center justify-center gap-2 border-y border-border py-10 text-sm text-muted-foreground">
              <Loader2 className="h-4 w-4 animate-spin text-brand-400/80" />
              불러오는 중…
            </div>
          ) : (
            <ul className="grid grid-cols-1 gap-x-8 border-t-2 border-foreground sm:grid-cols-2 lg:grid-cols-3">
              {visibleNames.map((name) => (
                <li key={name} className="min-w-0">
                  <Link
                    href={`/records/${encodeURIComponent(name)}`}
                    className="group flex items-center justify-between gap-3 border-b border-border py-3 transition-colors hover:text-brand-link"
                  >
                    <div className="flex min-w-0 items-center gap-1.5">
                      <WrestlerAvatar photo={wrestlerPhoto(name)} className="mr-1.5 size-9" />
                      <span className="truncate text-sm font-semibold text-foreground transition-colors group-hover:text-brand-link">
                        {name}
                      </span>
                      <ChampionBeltBadges belts={state.championMap.get(name) ?? []} />
                      {state.brandMap.get(name) && (
                        <span className="shrink-0 text-xs text-muted-foreground">
                          {state.brandMap.get(name)}
                        </span>
                      )}
                    </div>
                    <span
                      aria-hidden
                      className="shrink-0 text-xs text-muted-foreground transition-colors group-hover:text-brand-link"
                    >
                      →
                    </span>
                  </Link>
                </li>
              ))}
            </ul>
          )}

          {/* CC BY·BY-SA 표기 조건 — 목록에 보이는 사진만 적는다. 길어서 접어 둔다. */}
          {!state.loading && credited.length > 0 && (
            <details className="mt-6 text-xs text-muted-foreground">
              <summary className="cursor-pointer hover:text-foreground">
                사진 출처 {credited.length}장 · 위키미디어 공용 · WWE.com
              </summary>
              <PhotoCredits items={credited} className="mt-2 leading-relaxed" />
            </details>
          )}

          {!state.loading && visibleNames.length === 0 && emptyMessage && (
            <div className="py-10 text-center text-sm text-muted-foreground">{emptyMessage}</div>
          )}
        </section>
      </div>
    </WweArenaShell>
  );
}
