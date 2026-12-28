"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ExternalLink, Search, TrendingUp } from "lucide-react";
import {
  fetchPageviewRisers,
  type PageviewRiser,
  type PageviewRisers,
  type RiserTag,
} from "@/lib/data-center-api";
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

function shortSource(domain: string): string {
  return domain.replace(/^www\./, "");
}

function shortDate(iso: string): string {
  return new Date(iso).toLocaleDateString("ko-KR", {
    month: "numeric",
    day: "numeric",
    timeZone: "Asia/Seoul",
  });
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

function RiserRow({ riser, rank }: { riser: PageviewRiser; rank: number }) {
  const tags = riser.tags ?? [];
  const headlines = (riser.headlines ?? []).slice(0, HEADLINES_SHOWN);
  const hasEvidence = tags.length > 0 || headlines.length > 0;

  return (
    <li className="py-2.5">
      <div className="flex items-center gap-3">
        <span className="w-4 text-right text-sm tabular-nums text-muted-foreground">{rank}</span>
        <Link
          href={`/records/${encodeURIComponent(riser.wrestlerName)}`}
          className="min-w-0 flex-1 truncate text-sm font-medium text-foreground hover:underline"
        >
          {riser.wrestlerName}
        </Link>
        <span className="text-xs tabular-nums text-muted-foreground">
          {riser.previousViews.toLocaleString()} → {riser.currentViews.toLocaleString()}
        </span>
        <span className="w-14 text-right text-sm font-bold tabular-nums text-data">
          ×{riser.ratio.toFixed(1)}
        </span>
      </div>

      <div className="mt-1.5 space-y-1 pl-7">
        {tags.length > 0 && (
          <div className="flex flex-wrap gap-1.5">
            {tags.map((tag) => (
              <TagChip key={`${tag.kind}-${tag.label}`} tag={tag} />
            ))}
          </div>
        )}
        {headlines.map((headline) => (
          <a
            key={headline.url}
            href={headline.url}
            target="_blank"
            rel="noopener noreferrer"
            className="group flex items-baseline gap-1.5 text-xs text-muted-foreground hover:text-foreground"
          >
            <ExternalLink className="size-3 shrink-0 translate-y-0.5" aria-hidden />
            <span className="min-w-0 truncate group-hover:underline">{headline.title}</span>
            <span className="shrink-0 tabular-nums">
              {shortSource(headline.source)} · {shortDate(headline.publishedAt)}
            </span>
          </a>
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

  useEffect(() => {
    let cancelled = false;
    void fetchPageviewRisers(5).then((result) => {
      if (!cancelled) setData(result);
    });
    return () => {
      cancelled = true;
    };
  }, []);

  if (!data || data.risers.length === 0) return null;

  return (
    <div className={cn("rounded-2xl border border-border bg-card p-5 sm:p-6", className)}>
      <div className="mb-2">
        <h3 className="flex items-center gap-1.5 text-lg font-bold text-foreground">
          <TrendingUp className="size-4 shrink-0 text-data" aria-hidden />
          이번 주 주목도 급상승
        </h3>
        <p className="mt-0.5 text-xs text-muted-foreground">
          위키백과 조회수 · {data.currentStart}~{data.currentEnd} vs 앞선 7일 · 비교 {data.compared}
          명 · 기사는 레슬링 매체 RSS에서 그 주에 나온 것만
        </p>
      </div>
      <ol className="divide-y divide-border">
        {data.risers.map((riser, i) => (
          <RiserRow key={riser.wrestlerName} riser={riser} rank={i + 1} />
        ))}
      </ol>
    </div>
  );
}
