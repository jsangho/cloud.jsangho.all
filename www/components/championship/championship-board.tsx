"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Crown, Loader2, Users } from "lucide-react";
import { cn } from "@/lib/utils";
import {
  fetchChampionshipBoard,
  type BrandRoster,
  type ChampionshipTier,
  type TitleReign,
} from "@/lib/championship-api";
import { formatChampionshipDate, groupTitlesByTier } from "@/lib/wwe-current-champions";
import { beltImage } from "@/lib/wwe-assets";
import { wrestlerPhoto } from "@/lib/wrestler-photos";
import { PhotoCredits, WrestlerAvatar } from "@/components/wrestler-photo";
import { BrandMark } from "@/components/wwe-logos";

/** 벨트 역대 기록 페이지 — 벨트 이름은 어디서든 그리로 간다. */
function beltHref(beltName: string): string {
  return `/data-center/championships/${encodeURIComponent(beltName)}`;
}

/** 챔피언 사진 — 태그팀은 멤버마다 겹쳐 세운다. 사진 없는 사람은 빈 원으로 자리만 지킨다. */
function ChampionPhotos({ reign, tier }: { reign: TitleReign; tier: ChampionshipTier }) {
  if (reign.champions.length === 0) return null;
  const size = tier === "main" ? "size-16 sm:size-20" : "size-10";
  return (
    <div className="flex -space-x-3">
      {reign.champions.map((name) => (
        <WrestlerAvatar
          key={name}
          photo={wrestlerPhoto(name)}
          className={cn(size, "ring-2 ring-card")}
        />
      ))}
    </div>
  );
}

const BRAND_ACCENT: Record<
  BrandRoster["accent"],
  { border: string; badge: string; label: string }
> = {
  red: {
    border: "border-red-300/60 dark:border-red-700/45",
    badge:
      "border-red-400/50 bg-red-50 text-red-700 dark:border-red-600/50 dark:bg-red-950/40 dark:text-red-200",
    label: "text-red-600 dark:text-red-300/90",
  },
  blue: {
    border: "border-blue-300/60 dark:border-blue-700/45",
    badge:
      "border-blue-400/50 bg-blue-50 text-blue-700 dark:border-blue-600/50 dark:bg-blue-950/40 dark:text-blue-200",
    label: "text-blue-600 dark:text-blue-300/90",
  },
  gold: {
    border: "border-brand-300/60 dark:border-brand-600/45",
    badge:
      "border-brand-400/50 bg-brand-50 text-brand-700 dark:border-brand-600/50 dark:bg-brand-950/40 dark:text-brand-200",
    label: "text-brand-600 dark:text-brand-300/90",
  },
  purple: {
    border: "border-violet-300/60 dark:border-violet-700/45",
    badge:
      "border-violet-400/50 bg-violet-50 text-violet-700 dark:border-violet-600/50 dark:bg-violet-950/40 dark:text-violet-200",
    label: "text-violet-600 dark:text-violet-300/90",
  },
};

function ChampionNameLink({ name }: { name: string }) {
  return (
    <Link
      href={`/records/${encodeURIComponent(name)}`}
      className="transition-colors hover:text-brand-100 hover:underline hover:underline-offset-2"
    >
      {name}
    </Link>
  );
}

function ChampionNames({ reign, tier }: { reign: TitleReign; tier: ChampionshipTier }) {
  // 공석은 챔피언 없는 재위다 — 서버가 빈 목록으로 준다. "—"는 데이터가 빠진 것처럼 읽힌다.
  if (reign.champions.length === 0) {
    return <span className="block text-muted-foreground">공석</span>;
  }

  const isTag = tier === "tag" && reign.champions.length > 1;

  if (isTag) {
    return (
      <div className="flex flex-wrap items-center gap-x-1.5 gap-y-1">
        {reign.champions.map((name, i) => (
          <span key={name} className="inline-flex items-center">
            {i > 0 ? (
              <span className="mx-1 text-muted-foreground" aria-hidden>
                &
              </span>
            ) : null}
            <ChampionNameLink name={name} />
          </span>
        ))}
      </div>
    );
  }

  return (
    <span className="block">
      <ChampionNameLink name={reign.champions[0]} />
    </span>
  );
}

function TitleCard({
  reign,
  tier,
  accent,
}: {
  reign: TitleReign;
  tier: ChampionshipTier;
  accent: BrandRoster["accent"];
}) {
  const styles = BRAND_ACCENT[accent];
  const isMain = tier === "main";
  const isTag = tier === "tag";
  const isOther = tier === "other";
  const belt = beltImage(reign.beltName);

  return (
    <article
      className={cn(
        "championship-card group relative overflow-hidden rounded-2xl border bg-card p-4 transition-colors duration-200",
        styles.border,
        isMain && "championship-card-main sm:p-6",
        isTag && "championship-card-tag",
        isOther && "championship-card-other",
      )}
    >
      <div
        aria-hidden
        className="pointer-events-none absolute inset-0 opacity-0 transition-opacity duration-300 group-hover:opacity-100 bg-[radial-gradient(ellipse_80%_60%_at_50%_0%,rgba(251,191,36,0.08),transparent_70%)]"
      />

      <div className="relative z-10 flex h-full flex-col">
        <div className="mb-3 flex items-start justify-between gap-2">
          <Link
            href={beltHref(reign.beltName)}
            className={cn(
              "font-medium leading-snug text-muted-foreground transition-colors hover:text-foreground hover:underline dark:text-stone-400",
              isMain ? "text-xs sm:text-sm" : "text-xs",
            )}
          >
            {reign.beltName}
          </Link>
          {belt ? (
            // eslint-disable-next-line @next/next/no-img-element -- 정적 벨트 사진, images.unoptimized 설정
            <img
              src={belt}
              alt=""
              aria-hidden
              className={cn("w-auto shrink-0 object-contain", isMain ? "h-10 sm:h-12" : "h-7")}
            />
          ) : isMain ? (
            <Crown className="h-4 w-4 shrink-0 text-brand-400/80 sm:h-5 sm:w-5" aria-hidden />
          ) : isTag ? (
            <Users className="h-3.5 w-3.5 shrink-0 text-muted-foreground" aria-hidden />
          ) : null}
        </div>

        <div className="mt-auto space-y-2">
          <ChampionPhotos reign={reign} tier={tier} />
          {reign.teamName ? (
            <p
              className={cn(
                "font-sport font-bold uppercase tracking-wide text-brand-700 dark:text-brand-200/85",
                isTag ? "text-sm sm:text-base" : "text-xs",
              )}
            >
              {reign.teamName}
            </p>
          ) : null}
          <div
            className={cn(
              "font-bold tracking-tight text-foreground",
              isMain && "font-sport text-2xl font-normal sm:text-3xl md:text-4xl",
              tier === "secondary" && "text-lg sm:text-xl",
              isTag && "text-base sm:text-lg",
              isOther && "text-sm sm:text-base",
            )}
          >
            <ChampionNames reign={reign} tier={tier} />
          </div>
        </div>

        <p className="mt-2 text-xs font-medium text-muted-foreground">
          {formatChampionshipDate(reign.wonAt)}
          {reign.champions.length === 0 ? "부터 공석" : null}
          {reign.wonEvent ? <span className="text-stone-600"> · {reign.wonEvent}</span> : null}
        </p>
      </div>
    </article>
  );
}

function TierGrid({
  tier,
  titles,
  accent,
}: {
  tier: ChampionshipTier;
  titles: TitleReign[];
  accent: BrandRoster["accent"];
}) {
  if (titles.length === 0) return null;

  return (
    <div
      className={cn(
        "grid gap-3",
        tier === "main" && "sm:grid-cols-2",
        tier === "secondary" && "sm:grid-cols-2",
        tier === "tag" && "sm:grid-cols-2",
        tier === "other" && "sm:grid-cols-2 lg:grid-cols-3",
      )}
    >
      {titles.map((reign) => (
        <TitleCard
          key={`${reign.beltName}:${reign.champions.join("+")}`}
          reign={reign}
          tier={tier}
          accent={accent}
        />
      ))}
    </div>
  );
}

function BrandSection({ brand }: { brand: BrandRoster }) {
  const styles = BRAND_ACCENT[brand.accent];
  const groups = groupTitlesByTier(brand.titles);

  return (
    <section
      className={cn("rounded-xl border bg-card p-4 sm:p-6", styles.border)}
      aria-labelledby={`brand-${brand.id}`}
    >
      <header className="mb-6 flex flex-wrap items-end justify-between gap-3 border-b border-border pb-4">
        <div>
          {brand.id === "global" ? (
            <p
              className={cn(
                "font-sport text-xs font-bold uppercase tracking-[0.2em]",
                styles.label,
              )}
            >
              Cross-Brand
            </p>
          ) : (
            <BrandMark brand={brand.id} className="h-7" />
          )}
          <h2
            id={`brand-${brand.id}`}
            className="mt-1 text-xl font-extrabold text-foreground sm:text-2xl"
          >
            {brand.label}
          </h2>
          <p className="mt-1 text-xs font-medium text-muted-foreground">{brand.tagline}</p>
        </div>
        <span
          className={cn(
            "rounded-full border px-2.5 py-1 text-xs font-bold uppercase tracking-wide",
            styles.badge,
          )}
        >
          {brand.titles.length} titles
        </span>
      </header>

      <div className="space-y-6">
        {groups.map(({ tier, label, titles }) => (
          <div key={tier}>
            <h3 className="mb-3 text-xs font-bold uppercase tracking-wider text-muted-foreground">
              {label}
            </h3>
            <TierGrid tier={tier} titles={titles} accent={brand.accent} />
          </div>
        ))}
      </div>
    </section>
  );
}

type ChampionshipBoardState = {
  loading: boolean;
  unavailable: boolean;
  asOf: string;
  brands: BrandRoster[];
};

const initialState: ChampionshipBoardState = {
  loading: true,
  unavailable: false,
  asOf: "",
  brands: [],
};

export function ChampionshipBoard() {
  const [state, setState] = useState<ChampionshipBoardState>(initialState);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      setState((prev) => ({ ...prev, loading: true, unavailable: false }));
      const board = await fetchChampionshipBoard();
      if (cancelled) return;
      if (!board) {
        setState({ loading: false, unavailable: true, asOf: "", brands: [] });
        return;
      }
      setState({
        loading: false,
        unavailable: false,
        asOf: board.asOf,
        brands: board.brands,
      });
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  if (state.loading) {
    return (
      <div className="flex items-center justify-center gap-2 rounded-2xl border border-stone-300/50 dark:border-stone-700/50 bg-stone-100/50 dark:bg-stone-950/50 px-4 py-10 text-sm text-muted-foreground dark:text-stone-400">
        <Loader2 className="h-4 w-4 animate-spin text-brand-400/80" />
        불러오는 중…
      </div>
    );
  }

  if (state.unavailable || state.brands.length === 0) {
    return (
      <div className="rounded-2xl border border-dashed border-stone-300/50 dark:border-stone-700/50 bg-stone-100/40 dark:bg-stone-950/40 px-4 py-10 text-center text-sm text-muted-foreground dark:text-stone-400">
        챔피언십 정보를 불러오지 못했습니다. 백엔드가 켜져 있는지 확인해 주세요.
      </div>
    );
  }

  const asOfLabel = formatChampionshipDate(state.asOf);
  const champions = [...new Set(state.brands.flatMap((b) => b.titles.flatMap((t) => t.champions)))];
  const credited = champions.flatMap((name) => {
    const photo = wrestlerPhoto(name);
    return photo ? [{ name, photo }] : [];
  });

  return (
    <div className="space-y-8 sm:space-y-10">
      {state.brands.map((brand) => (
        <BrandSection key={brand.id} brand={brand} />
      ))}

      <p className="text-center text-xs font-medium text-stone-600">
        기준일 {asOfLabel} · WWE 공식 브랜드·타이틀 구분
      </p>
      <PhotoCredits items={credited} className="leading-relaxed" />
    </div>
  );
}
