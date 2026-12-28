"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { TrendingUp } from "lucide-react";
import { fetchPageviewRisers, type PageviewRisers } from "@/lib/data-center-api";
import { cn } from "@/lib/utils";

/**
 * 이번 주 주목도 급상승 — 선수 위키백과 문서의 **사람 조회수**를 지난주와 견준다.
 *
 * 데이터 카드라 블루(§2)다. 배수만 크게 세우지 않고 **두 주의 실제 조회수를 함께**
 * 적는다 — 2배가 300→600인지 3만→6만인지 읽혀야 한다(§14). 지난주가 너무 작은
 * 선수는 서버가 이미 뺐다(`minBaseline`). 받은 것이 없으면 카드를 그리지 않는다.
 */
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
            {data.compared}명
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
          </li>
        ))}
      </ol>
    </div>
  );
}
