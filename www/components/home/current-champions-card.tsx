"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { SectionHeading } from "@/components/section-heading";
import { fetchChampionshipBoard, type BrandRoster, type TitleReign } from "@/lib/championship-api";
import { fetchBeltReigns, type TitleReignRow } from "@/lib/data-center-api";

/** 맨 위 큰 칸 — Raw · SmackDown 메인 타이틀. 그 아래 두 브랜드의 나머지, 맨 아래 NXT 메인만. */
const TOP_BRANDS = new Set(["raw", "smackdown"]);

/** 보드의 브랜드 이름(「Friday Night SmackDown」)은 좁은 칸에서 일수까지 밀어내 줄여 쓴다. */
const BRAND_SHORT: Record<string, string> = { raw: "Raw", smackdown: "SmackDown", nxt: "NXT" };

/**
 * 브랜드 구분은 색이 아니라 **실제 브랜드 로고**가 맡는다 (2026-12-28). 브랜드 색은 챔피언 보드
 * 밖으로 가져가지 않는다는 규칙(DESIGN §2)이 있어서다 — 로고에는 이미 브랜드 색이 들어 있다.
 */
const BRAND_LOGOS: Record<string, string> = {
  raw: "/brands/raw.webp",
  smackdown: "/brands/smackdown.webp",
  nxt: "/brands/nxt.webp",
};

type Title = TitleReign & { brandId: BrandRoster["id"]; brandLabel: string };
/** 큰 칸 아래 브랜드별 묶음 — Raw 나머지 · SmackDown 나머지 · NXT 메인. */
type BrandGroup = { id: BrandRoster["id"]; label: string; titles: Title[] };
type Sections = { mains: Title[]; groups: BrandGroup[] };

/** 파일 이름이 벨트 이름 규칙과 다른 것만 적는다 — 나머지는 `beltFile` 이 이름에서 만든다. */
const BELT_FILE_OVERRIDES: Record<string, string> = {
  "WWE Intercontinental Championship": "intercontinental_championship",
  "Women's Intercontinental Championship": "wwe_womens_intercontinental_championship",
  "WWE United States Championship": "united_states_championship",
  "Women's United States Championship": "wwe_womens_united_states_championship",
};

/** `Women's World Championship` → `womens_world_championship` — `public/belts/` 파일 이름 규칙. */
function beltFile(beltName: string): string {
  return (
    BELT_FILE_OVERRIDES[beltName] ??
    beltName
      .toLowerCase()
      .replace(/['’]/g, "")
      .replace(/[^a-z0-9]+/g, "_")
      .replace(/^_|_$/g, "")
  );
}

/** 획득일부터 오늘(KST)까지 — 획득 당일을 1일째로 센다. */
function reignDay(wonAt: string): number | null {
  const [y, m, d] = wonAt.split("-").map(Number);
  if (!y || !m || !d) return null;
  const today = new Date(new Date().toLocaleString("en-US", { timeZone: "Asia/Seoul" }));
  const start = Date.UTC(y, m - 1, d);
  const now = Date.UTC(today.getFullYear(), today.getMonth(), today.getDate());
  const days = Math.floor((now - start) / 86_400_000) + 1;
  return days > 0 ? days : null;
}

function isVacant(title: TitleReign): boolean {
  return !title.teamName && title.champions.length === 0;
}

function holder(title: TitleReign): string {
  return isVacant(title) ? "공석" : title.teamName || title.champions.join(" · ");
}

/** 공석이면 「획득」·「n일째」를 쓰지 않는다 — 날짜가 무엇의 날짜인지 모른다. */
function reignLabel(title: TitleReign): string | null {
  if (isVacant(title)) return null;
  const day = reignDay(title.wonAt);
  return day != null ? `${day}일째` : null;
}

function beltHref(title: TitleReign): string {
  return `/data-center/championships/${encodeURIComponent(title.beltName)}`;
}

function toSections(brands: BrandRoster[]): Sections {
  const tagged = brands.flatMap((brand) =>
    brand.titles.map((t) => ({
      ...t,
      brandLabel: BRAND_SHORT[brand.id] ?? brand.label,
      brandId: brand.id,
    })),
  );
  const group = (id: BrandRoster["id"], keep: (t: Title) => boolean): BrandGroup => ({
    id,
    label: BRAND_SHORT[id] ?? id,
    titles: tagged.filter((t) => t.brandId === id && keep(t)),
  });
  return {
    mains: tagged.filter((t) => TOP_BRANDS.has(t.brandId) && t.tier === "main"),
    groups: [
      group("raw", (t) => t.tier !== "main"),
      group("smackdown", (t) => t.tier !== "main"),
      group("nxt", (t) => t.tier === "main"),
    ].filter((g) => g.titles.length > 0),
  };
}

/** 지금 재위가 그 벨트 역대 재위 중 기간으로 몇 위인가 — 날짜가 있는 재위만 센다. */
type ReignRank = { rank: number; of: number };

function rankCurrent(reigns: TitleReignRow[]): ReignRank | null {
  const dated = reigns.filter((r) => !r.isVacancy && r.days != null);
  const current = dated.find((r) => r.isCurrent);
  if (!current || current.days == null) return null;
  const days = current.days;
  return { rank: 1 + dated.filter((r) => (r.days ?? 0) > days).length, of: dated.length };
}

const LINK_FOCUS =
  "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-foreground";

/** 브랜드 로고 — 장식이 아니라 구분 표시라 이웃 글자(sr-only·제목)가 이름을 말한다. */
function BrandLogo({ id, className }: { id: string; className?: string }) {
  const src = BRAND_LOGOS[id];
  if (!src) return null;
  return (
    // eslint-disable-next-line @next/next/no-img-element -- 정적 로고, images.unoptimized 설정
    <img src={src} alt="" aria-hidden className={`w-auto object-contain ${className ?? ""}`} />
  );
}

/** 큰 칸 — 벨트 사진이 주인공. 투명 배경 금속이라 `dark` 면 위에 세운다(DESIGN §2 구역 예외). */
function MainTitleCard({ title, rank }: { title: Title; rank?: ReignRank }) {
  const reign = reignLabel(title);
  return (
    <Link
      href={beltHref(title)}
      className={`dark relative flex flex-col rounded-xl bg-card p-4 pt-9 text-center text-foreground transition-colors hover:bg-card-2 ${LINK_FOCUS}`}
    >
      <BrandLogo id={title.brandId} className="absolute top-2.5 left-3 h-6" />
      <span className="sr-only">{title.brandLabel}</span>
      {/* eslint-disable-next-line @next/next/no-img-element -- 정적 벨트 사진, images.unoptimized 설정 */}
      <img
        src={`/belts/hero/${beltFile(title.beltName)}.webp`}
        alt=""
        aria-hidden
        className="mx-auto h-auto w-full"
      />
      <p className="mt-2 font-sport text-2xl leading-tight">{holder(title)}</p>
      <p className="mt-1 line-clamp-2 text-xs text-muted-foreground">{title.beltName}</p>
      <p className="mt-auto pt-1 text-xs text-muted-foreground tabular-nums">{reign}</p>
      {/* 분모를 같이 쓴다(DESIGN §14) — 「3위」만 쓰면 몇 명 중인지 모른다. */}
      {rank && (
        <p
          className="text-xs font-semibold text-foreground tabular-nums"
          title={`위키백과 역대 재위 표 기준 · 날짜가 남은 재위 ${rank.of}회 중 기간 순위(지금 재위는 오늘까지)`}
        >
          {rank.rank === 1 ? "역대 최장 재위" : `역대 재위 기간 ${rank.rank}위 / ${rank.of}`}
        </p>
      )}
    </Link>
  );
}

/** 작은 줄 — 작은 벨트 + 챔피언 + 재위 일수. 밝은 면 그대로다. */
function TitleRow({ title }: { title: Title }) {
  const reign = reignLabel(title);
  return (
    <li className="border-b border-border">
      <Link
        href={beltHref(title)}
        className={`flex items-center gap-4 py-2.5 transition-colors hover:bg-surface-2 ${LINK_FOCUS}`}
      >
        {/* eslint-disable-next-line @next/next/no-img-element -- 정적 벨트 사진 */}
        <img
          src={`/belts/${beltFile(title.beltName)}.webp`}
          alt=""
          aria-hidden
          className="h-8 w-16 shrink-0 object-contain"
        />
        <span className="min-w-0 flex-1">
          <span className="block truncate font-bold text-foreground">{holder(title)}</span>
          <span className="block truncate text-xs text-muted-foreground">{title.beltName}</span>
        </span>
        {reign && (
          <span className="shrink-0 text-sm font-semibold text-foreground tabular-nums">
            {reign}
          </span>
        )}
      </Link>
    </li>
  );
}

/**
 * 홈의 현재 챔피언 — **실제 벨트 사진 + 챔피언 보드 데이터** (2026-12-28).
 *
 * 위계는 사용자가 정했다: Raw · SmackDown 메인 넷이 가장 크게 맨 위, 두 브랜드의 나머지가
 * 그 아래 줄로, 맨 아래 NXT 메인만. 그 밖(NXT 2선·Evolve·ID 등)은 「더보기」의 챔피언 보드에 있다.
 * 보드가 안 오면 구역째 사라진다 — 지어낸 챔피언을 보여 주지 않는다.
 */
export function CurrentChampionsCard() {
  const [sections, setSections] = useState<Sections | null>(null);
  const [ranks, setRanks] = useState<Record<string, ReignRank>>({});

  useEffect(() => {
    let alive = true;
    fetchChampionshipBoard().then((board) => {
      if (alive) setSections(toSections(board?.brands ?? []));
    });
    return () => {
      alive = false;
    };
  }, []);

  // 큰 카드 넷만 순위를 단다 — 홈에서 벨트마다 요청을 보내지 않는다. 실패한 벨트는 그냥 빠진다.
  const mainBelts = sections?.mains.map((t) => t.beltName).join("|") ?? "";
  useEffect(() => {
    if (!mainBelts) return;
    let alive = true;
    const belts = mainBelts.split("|");
    Promise.all(belts.map((belt) => fetchBeltReigns(belt))).then((all) => {
      if (!alive) return;
      const next: Record<string, ReignRank> = {};
      all.forEach((data, i) => {
        const rank = data ? rankCurrent(data.reigns) : null;
        if (rank) next[belts[i]] = rank;
      });
      setRanks(next);
    });
    return () => {
      alive = false;
    };
  }, [mainBelts]);

  if (sections === null) {
    return <div className="min-h-96 animate-pulse rounded-xl bg-surface-2" aria-hidden />;
  }
  const { mains, groups } = sections;
  if (mains.length === 0 && groups.length === 0) return null;

  return (
    <section aria-labelledby="home-champions-title" className="flex flex-col">
      <SectionHeading
        id="home-champions-title"
        title="현재 챔피언"
        action={
          <Link
            href="/data-center/championships"
            className={`text-sm font-semibold text-brand-800 hover:underline dark:text-brand-300 ${LINK_FOCUS}`}
          >
            더보기
          </Link>
        }
      />

      {mains.length > 0 && (
        <div className="mt-4 grid grid-cols-2 gap-3">
          {mains.map((title) => (
            <MainTitleCard key={title.beltName} title={title} rank={ranks[title.beltName]} />
          ))}
        </div>
      )}

      {groups.map((g) => (
        <section key={g.id} aria-label={g.label} className="mt-5">
          <h3 className="flex items-center gap-2 text-sm font-bold text-foreground">
            <BrandLogo id={g.id} className="h-7" />
            <span className="sr-only">{g.label}</span>
            {g.id === "nxt" && (
              <span className="text-xs font-normal text-muted-foreground">메인 타이틀</span>
            )}
          </h3>
          <ul className="mt-1 border-t border-border">
            {g.titles.map((title) => (
              <TitleRow key={title.beltName} title={title} />
            ))}
          </ul>
        </section>
      ))}
    </section>
  );
}
