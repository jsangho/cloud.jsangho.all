"use client";

import { BrandMark } from "@/components/wwe-logos";
import { PhotoCredits, WrestlerAvatar } from "@/components/wrestler-photo";
import { wrestlerPhoto } from "@/lib/wrestler-photos";
import Link from "next/link";
import { useEffect, useState } from "react";
import { Search } from "lucide-react";
import {
  DataCenterShell,
  DataUnavailable,
  LoadingBlock,
} from "@/components/data-center/data-center-shell";
import { Pager } from "@/components/data-center/pager";
import { fetchWrestlerPage, formatWinRate, type WrestlerPage } from "@/lib/data-center-api";
import { cn } from "@/lib/utils";

const PAGE_SIZE = 24;

type ListState = {
  page: WrestlerPage | null;
  loading: boolean;
  failed: boolean;
};

/**
 * 선수 목록 (Phase 2 §5).
 *
 * **한 번에 다 받지 않는다** (§12) — 검색·브랜드·페이지를 서버에 넘기고 그 페이지만 받는다.
 * 브랜드 후보는 응답이 들고 오는 실제 DB 값이다: 화면에 목록을 박지 않는다 (§2).
 */
export default function DataCenterWrestlersPage() {
  const [query, setQuery] = useState("");
  const [brand, setBrand] = useState("");
  /** `"differs"`면 소개 연고지가 실제 출생지와 다른 선수만 본다. */
  const [hometown, setHometown] = useState("");
  const [page, setPage] = useState(1);
  const [state, setState] = useState<ListState>({
    page: null,
    loading: true,
    failed: false,
  });

  useEffect(() => {
    let cancelled = false;
    setState((prev) => ({ ...prev, loading: true }));
    // 타이핑마다 부르지 않는다 — 멈춘 뒤에 한 번 간다.
    const timer = setTimeout(() => {
      void (async () => {
        const result = await fetchWrestlerPage({
          q: query,
          brand,
          hometown,
          page,
          size: PAGE_SIZE,
        });
        if (cancelled) return;
        setState({ page: result, loading: false, failed: result === null });
      })();
    }, 250);
    return () => {
      cancelled = true;
      clearTimeout(timer);
    };
  }, [query, brand, hometown, page]);

  const brands = state.page?.brands ?? [];
  const differsTotal = state.page?.hometownDiffersTotal ?? 0;

  return (
    <DataCenterShell
      title="선수"
      description="현 로스터와 역대 PLE 통산 전적(위키백과 결과표 기준)."
    >
      <div className="mb-5 flex flex-col gap-3">
        <label className="relative block">
          <span className="sr-only">선수 검색</span>
          <Search
            className="pointer-events-none absolute left-3 top-1/2 size-4 -translate-y-1/2 text-muted-foreground"
            aria-hidden
          />
          <input
            type="search"
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setPage(1);
            }}
            placeholder="링네임 또는 본명으로 검색"
            className="h-10 w-full rounded-lg border border-border bg-card pl-9 pr-3 text-sm text-foreground placeholder:text-muted-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring"
          />
        </label>

        {brands.length > 0 && (
          <div className="-mx-4 overflow-x-auto px-4 pb-1">
            <ul className="flex min-w-max items-center gap-1.5" aria-label="브랜드 필터">
              <li>
                <FilterChip
                  active={brand === ""}
                  onClick={() => {
                    setBrand("");
                    setPage(1);
                  }}
                >
                  전체
                </FilterChip>
              </li>
              {brands.map((name) => (
                <li key={name}>
                  <FilterChip
                    active={brand === name}
                    onClick={() => {
                      setBrand(name);
                      setPage(1);
                    }}
                  >
                    {name}
                  </FilterChip>
                </li>
              ))}
            </ul>
          </div>
        )}

        {/* **케이페이브 칩.** 방송이 부르는 연고지와 실제 출생지가 다른 선수다 —
            이 서비스 이름이 가리키는 바로 그 간극이라 브랜드 옆에 따로 세운다.
            수는 검색·브랜드와 무관한 전체 기준이라 칩을 눌러도 바뀌지 않는다. */}
        {differsTotal > 0 && (
          <div>
            <FilterChip
              active={hometown === "differs"}
              onClick={() => {
                setHometown(hometown === "differs" ? "" : "differs");
                setPage(1);
              }}
            >
              소개 ≠ 실제 출신 {differsTotal}명
            </FilterChip>
          </div>
        )}
      </div>

      {state.loading ? (
        <LoadingBlock rows={5} />
      ) : state.failed || !state.page ? (
        <DataUnavailable what="선수 목록" />
      ) : state.page.items.length === 0 ? (
        <p className="rounded-xl border border-dashed border-border px-4 py-8 text-center text-sm text-muted-foreground">
          조건에 맞는 선수가 없습니다.
        </p>
      ) : (
        <>
          <p className="mb-3 text-sm text-muted-foreground">
            <span className="tabular-nums text-foreground">{state.page.total}</span>명 중{" "}
            {state.page.items.length}명
          </p>
          <ul className="grid grid-cols-1 gap-2 sm:grid-cols-2 lg:grid-cols-3">
            {state.page.items.map((row) => (
              <li key={row.name}>
                <Link
                  href={`/records/${encodeURIComponent(row.name)}`}
                  className="flex h-full flex-col gap-2 rounded-xl border border-border bg-card p-4 transition-colors hover:bg-card-2"
                >
                  <div className="flex items-center justify-between gap-3">
                    <span className="flex min-w-0 items-center gap-3">
                      <WrestlerAvatar photo={wrestlerPhoto(row.name)} className="size-12" />
                      <span className="min-w-0 truncate font-sport text-lg text-foreground">
                        {row.name}
                      </span>
                    </span>
                    <BrandMark brand={row.brand} className="h-5" />
                  </div>

                  {row.matches === 0 ? (
                    <p className="text-xs text-muted-foreground">
                      기록된 PLE 통산 전적이 없습니다.
                    </p>
                  ) : (
                    <p className="flex flex-wrap items-baseline gap-x-2 text-sm">
                      <span className="text-xs text-muted-foreground">PLE 통산</span>
                      <span className="font-bold tabular-nums text-foreground">
                        {formatWinRate(row.winRate)}
                      </span>
                      <span className="tabular-nums text-muted-foreground">
                        {row.wins}승 {row.losses}패
                      </span>
                      <span className="text-xs text-muted-foreground">· {row.matches}경기</span>
                    </p>
                  )}

                  {/* **두 지명을 함께 적는다.** 판정 규칙이 도시만 보므로
                      경계에 있는 값(`Kansas` ↔ `Kansas City`)은 사람이 보고
                      판단할 수 있어야 한다. 같을 때는 한 줄만 적는다. */}
                  {row.birthPlace && (
                    <p className="flex flex-col gap-0.5 text-xs text-muted-foreground">
                      <span className="truncate">출신 {row.birthPlace}</span>
                      {row.hometownDiffers && row.billedFrom && (
                        <span className="truncate text-brand-link">소개 {row.billedFrom}</span>
                      )}
                    </p>
                  )}

                  <p className="mt-auto flex flex-wrap gap-x-2 text-xs text-muted-foreground">
                    {row.titles > 0 && <span className="text-brand-link">벨트 {row.titles}회</span>}
                    {row.stableTeam && <span>{row.stableTeam}</span>}
                  </p>
                </Link>
              </li>
            ))}
          </ul>
          <PhotoCredits
            items={state.page.items.flatMap((row) => {
              const photo = wrestlerPhoto(row.name);
              return photo ? [{ name: row.name, photo }] : [];
            })}
            className="mt-4 leading-relaxed"
          />
          <Pager
            page={state.page.page}
            size={state.page.size}
            total={state.page.total}
            onChange={setPage}
          />
        </>
      )}
    </DataCenterShell>
  );
}

function FilterChip({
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
        "inline-flex h-8 items-center rounded-lg border px-3 text-sm font-medium transition-colors",
        active
          ? "border-data-500/50 bg-data-surface text-data"
          : "border-border bg-card text-muted-foreground hover:bg-card-2 hover:text-foreground",
      )}
    >
      {children}
    </button>
  );
}
