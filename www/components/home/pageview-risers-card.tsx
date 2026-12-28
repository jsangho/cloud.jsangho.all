"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Search, UserRound } from "lucide-react";
import { SectionHeading } from "@/components/home/section-heading";
import { HeadlineItem } from "@/components/news/headline-item";
import {
  fetchPageviewRisers,
  type PageviewRiser,
  type PageviewRisers,
  type RiserTag,
} from "@/lib/data-center-api";
import { fetchWikiPhotos, type WikiPhoto } from "@/lib/wiki-photos";
import { cn } from "@/lib/utils";

/**
 * 이번 주 주목도 급상승 — 선수 위키백과 문서의 **사람 조회수**를 지난주와 견준다.
 *
 * 데이터 카드라 블루(§2)다. 배수만 크게 세우지 않고 **두 주의 실제 조회수를 함께**
 * 적는다 — 2배가 300→600인지 3만→6만인지 읽혀야 한다(§14). 지난주가 너무 작은
 * 선수는 서버가 이미 뺐다(`minBaseline`). 받은 것이 없으면 카드를 그리지 않는다.
 *
 * **왜 떴는지는 우리가 쓰지 않는다** — 가진 기록만 보여 준다(2026-12-28).
 * - 꼬리표: 그 주 DB에 남은 일(타이틀 변동·PLE). 주간 TV 사건은 DB에 없어 빈 주가 많다.
 * - 헤드라인: 허용 매체 RSS에서 모은, 그 주에 나왔고 제목에 이름이 있는 기사.
 * - 둘 다 없을 때만 뉴스 검색 링크를 낸다(사람이 누르는 링크 — 서버는 긁지 않는다).
 */

const HEADLINES_SHOWN = 2;

function newsSearchUrl(name: string): string {
  const q = encodeURIComponent(`"${name}" WWE when:14d`);
  return `https://news.google.com/search?q=${q}&hl=en-US&gl=US&ceid=US:en`;
}

/** 타이틀 획득만 골드(성취 · §2). 나머지는 조용한 중립 칩 — 색만으로 뜻을 말하지 않고 글자로 적는다. */
function TagChip({ tag }: { tag: RiserTag }) {
  return (
    <span
      className={cn(
        "inline-flex items-center rounded-md border px-1.5 py-0.5 text-xs",
        tag.kind === "title_won"
          ? "border-brand-500/40 text-brand-700 dark:text-brand-300"
          : "border-border text-muted-foreground",
      )}
    >
      {tag.label}
    </span>
  );
}

type ViewsBarProps = {
  previous: number;
  current: number;
  /** 다섯 명 중 가장 큰 이번 주 조회수 — 막대 길이의 분모. */
  max: number;
};

/**
 * 두 주 조회수를 한 막대에 겹친다 — 옅은 칸이 앞선 7일, 진한 꼬리가 늘어난 몫이다.
 * 배수(×11.5)만 보면 1,100→12,673과 12,802→43,278이 어느 쪽이 큰 관심인지 안 읽힌다.
 * 다섯 명이 **같은 분모**(최댓값)를 써서 줄끼리 길이가 비교된다(§16 가로 막대).
 */
function ViewsBar({ previous, current, max }: ViewsBarProps) {
  if (max <= 0) return null;
  const pct = (n: number) => `${Math.max(1, Math.round((n / max) * 100))}%`;
  return (
    <span
      className="relative block h-1.5 w-full overflow-hidden rounded-full bg-surface-2"
      aria-hidden
    >
      <span
        className="absolute inset-y-0 left-0 rounded-full bg-data"
        style={{ width: pct(current) }}
      />
      <span
        className="absolute inset-y-0 left-0 rounded-full bg-data-200 dark:bg-data-700"
        style={{ width: pct(previous) }}
      />
    </span>
  );
}

/**
 * 선수 사진 — 위키미디어 공용 자유 라이선스(2026-12-28). 홈 하단에 선수 얼굴이 하나도
 * 없어 이름과 숫자만 있었다(slop-audit VISUAL-06). 사진이 없으면 같은 크기의 빈 원이다.
 */
function RiserPhoto({ photo }: { photo: WikiPhoto | undefined }) {
  if (!photo) {
    return (
      <span
        className="flex size-11 shrink-0 items-center justify-center rounded-full bg-surface-2 text-muted-foreground"
        aria-hidden
      >
        <UserRound className="size-5" />
      </span>
    );
  }
  return (
    // eslint-disable-next-line @next/next/no-img-element -- 위키미디어 썸네일, images.unoptimized 설정
    <img
      src={photo.src}
      alt=""
      width={44}
      height={44}
      loading="lazy"
      className="size-11 shrink-0 rounded-full bg-surface-2 object-cover object-top"
    />
  );
}

type RiserRowProps = {
  riser: PageviewRiser;
  rank: number;
  maxViews: number;
  photo: WikiPhoto | undefined;
};

function RiserRow({ riser, rank, maxViews, photo }: RiserRowProps) {
  const tags = riser.tags ?? [];
  const headlines = (riser.headlines ?? []).slice(0, HEADLINES_SHOWN);
  const hasEvidence = tags.length > 0 || headlines.length > 0;
  const views = `${riser.previousViews.toLocaleString()} → ${riser.currentViews.toLocaleString()}`;

  return (
    <li className="py-3">
      <div className="flex items-center gap-3">
        <span className="w-5 text-right font-sport text-xl tabular-nums text-muted-foreground">
          {rank}
        </span>
        <RiserPhoto photo={photo} />
        <Link
          href={`/records/${encodeURIComponent(riser.wrestlerName)}`}
          className="min-w-0 flex-1 truncate text-base font-semibold text-foreground hover:underline"
        >
          {riser.wrestlerName}
        </Link>
        {/* 폰에서는 이름이 숫자에 밀려 잘렸다 — 조회수는 막대 위 줄로 내린다. */}
        <span className="hidden text-xs tabular-nums text-muted-foreground sm:inline">{views}</span>
        <span className="w-16 text-right text-lg font-bold tabular-nums text-data">
          ×{riser.ratio.toFixed(1)}
        </span>
      </div>

      <div className="mt-1.5 space-y-1 pl-[5.25rem] max-sm:pl-0">
        <p className="text-xs tabular-nums text-muted-foreground sm:hidden">{views}</p>
        <div className="pb-0.5 sm:pr-[4.75rem]">
          <ViewsBar previous={riser.previousViews} current={riser.currentViews} max={maxViews} />
        </div>
        {tags.length > 0 && (
          <div className="flex flex-wrap gap-1.5">
            {tags.map((tag) => (
              <TagChip key={`${tag.kind}-${tag.label}`} tag={tag} />
            ))}
          </div>
        )}
        {headlines.map((headline) => (
          <HeadlineItem key={headline.url} headline={headline} compact />
        ))}
        {!hasEvidence && (
          <a
            href={newsSearchUrl(riser.wrestlerName)}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center gap-1 text-xs text-muted-foreground hover:text-foreground hover:underline"
          >
            <Search className="size-3" aria-hidden />
            모은 기사에 없음 · 뉴스에서 찾아보기
          </a>
        )}
      </div>
    </li>
  );
}

export function PageviewRisersCard({ className }: { className?: string }) {
  const [data, setData] = useState<PageviewRisers | null>(null);
  const [photos, setPhotos] = useState<Map<string, WikiPhoto>>(new Map());

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      const result = await fetchPageviewRisers(5);
      if (cancelled) return;
      setData(result);
      const titles = (result?.risers ?? [])
        .map((riser) => riser.articleTitle)
        .filter((title): title is string => Boolean(title));
      // 사진은 곁가지다 — 목록을 먼저 그리고, 오면 끼운다.
      const found = await fetchWikiPhotos(titles);
      if (!cancelled) setPhotos(found);
    })();
    return () => {
      cancelled = true;
    };
  }, []);

  if (!data || data.risers.length === 0) return null;

  const maxViews = Math.max(...data.risers.map((riser) => riser.currentViews));
  const photoOf = (riser: PageviewRiser) =>
    riser.articleTitle ? photos.get(riser.articleTitle) : undefined;
  const credited = data.risers.flatMap((riser) => {
    const photo = photoOf(riser);
    return photo ? [{ name: riser.wrestlerName, photo }] : [];
  });

  return (
    <section className={className} aria-labelledby="home-risers-title">
      <SectionHeading
        id="home-risers-title"
        title="이번 주 주목도 급상승"
        note={`위키백과 조회수 · ${data.currentStart}~${data.currentEnd} vs 앞선 7일 · 비교 ${data.compared}명`}
      />
      <ol className="divide-y divide-border">
        {data.risers.map((riser, i) => (
          <RiserRow
            key={riser.wrestlerName}
            riser={riser}
            rank={i + 1}
            maxViews={maxViews}
            photo={photoOf(riser)}
          />
        ))}
      </ol>
      <p className="mt-2 border-t border-border pt-2 text-xs text-muted-foreground">
        막대의 옅은 칸은 앞선 7일, 진한 칸은 이번 주 · 기사는 그 주 레슬링 매체 헤드라인(기계 번역)
      </p>
      {/* CC BY·BY-SA 는 작가·라이선스 표기가 사용 조건이다 — 사진마다 원본으로 잇는다. */}
      {credited.length > 0 && (
        <p className="mt-1 text-xs text-muted-foreground">
          사진(원형으로 자름): 위키미디어 공용 —{" "}
          {credited.map(({ name, photo }, i) => (
            <span key={name}>
              {i > 0 && " · "}
              <a
                href={photo.filePage}
                target="_blank"
                rel="noopener noreferrer"
                className="hover:text-foreground hover:underline"
              >
                {name}
              </a>
              {photo.artist && ` (${photo.artist}`}
              {photo.license && (
                <>
                  {photo.artist ? ", " : " ("}
                  {photo.licenseUrl ? (
                    <a
                      href={photo.licenseUrl}
                      target="_blank"
                      rel="noopener noreferrer license"
                      className="hover:text-foreground hover:underline"
                    >
                      {photo.license}
                    </a>
                  ) : (
                    photo.license
                  )}
                </>
              )}
              {(photo.artist || photo.license) && ")"}
            </span>
          ))}
        </p>
      )}
    </section>
  );
}
