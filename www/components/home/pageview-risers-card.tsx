"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { Newspaper, TrendingUp } from "lucide-react";
import { fetchPageviewRisers, type PageviewRisers } from "@/lib/data-center-api";
import { cn } from "@/lib/utils";

/**
 * 이번 주 주목도 급상승 — 선수 위키백과 문서의 **사람 조회수**를 지난주와 견준다.
 *
 * 데이터 카드라 블루(§2)다. 배수만 크게 세우지 않고 **두 주의 실제 조회수를 함께**
 * 적는다 — 2배가 300→600인지 3만→6만인지 읽혀야 한다(§14). 지난주가 너무 작은
 * 선수는 서버가 이미 뺐다(`minBaseline`). 받은 것이 없으면 카드를 그리지 않는다.
 */
/**
 * 왜 올랐는지는 **사람이 뉴스에서 확인한다** — 사유를 우리가 적지 않는다.
 *
 * 자동으로 사유를 붙일 출처를 재 봤지만 믿을 만한 것이 없었다(2026-12-28):
 * 위키 편집 요약은 반달 되돌리기뿐이었고, 우리 DB(재위·PLE)는 주간 TV 사건을 모르며,
 * 모델에게 검색시키면 근거 없는 사유를 지어낼 수 있다. 그래서 그 선수의 최근 2주
 * 영어 뉴스 검색으로 보낸다. 이름을 따옴표로 묶고 WWE를 붙여 동명이인을 줄인다.
 */
function newsSearchUrl(name: string): string {
  const q = encodeURIComponent(`"${name}" WWE when:14d`);
  return `https://news.google.com/search?q=${q}&hl=en-US&gl=US&ceid=US:en`;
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
      <div className="mb-3 flex items-start justify-between gap-3">
        <div className="min-w-0">
          <h3 className="flex items-center gap-1.5 text-lg font-bold text-foreground">
            <TrendingUp className="size-4 shrink-0 text-data" aria-hidden />
            이번 주 주목도 급상승
          </h3>
          <p className="mt-0.5 text-xs text-muted-foreground">
            위키백과 조회수 · {data.currentStart}~{data.currentEnd} vs 앞선 7일 · 비교{" "}
            {data.compared}명 · 신문 아이콘으로 관련 뉴스를 찾아볼 수 있습니다
          </p>
        </div>
      </div>
      <ol className="divide-y divide-border">
        {data.risers.map((riser, i) => (
          <li key={riser.wrestlerName} className="flex items-center gap-3 py-2">
            <span className="w-4 text-right text-sm tabular-nums text-muted-foreground">
              {i + 1}
            </span>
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
            <a
              href={newsSearchUrl(riser.wrestlerName)}
              target="_blank"
              rel="noopener noreferrer"
              title={`${riser.wrestlerName} 최근 뉴스 검색 (새 창)`}
              aria-label={`${riser.wrestlerName}이 왜 올랐는지 최근 뉴스 검색 (새 창)`}
              className="inline-flex size-7 shrink-0 items-center justify-center rounded-md border border-border text-muted-foreground transition-colors hover:bg-card-2 hover:text-foreground"
            >
              <Newspaper className="size-3.5" aria-hidden />
            </a>
          </li>
        ))}
      </ol>
    </div>
  );
}
