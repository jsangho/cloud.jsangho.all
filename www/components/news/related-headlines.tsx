"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { HeadlineItem } from "@/components/news/headline-item";
import { fetchHeadlines, type Headline, type HeadlineCategory } from "@/lib/data-center-api";
import { cn } from "@/lib/utils";

/**
 * 선수·대회 페이지의 「관련 기사」 — 조건에 맞는 헤드라인 몇 줄과 `/news`로 가는 링크.
 * **받은 것이 없으면 절 전체를 그리지 않는다**(빈 상자를 세우지 않는다).
 */
export function RelatedHeadlines({
  heading,
  description,
  name,
  category,
  start,
  end,
  limit = 5,
  moreHref,
  className,
}: {
  heading: string;
  description?: string;
  name?: string;
  category?: HeadlineCategory;
  start?: string;
  end?: string;
  limit?: number;
  moreHref?: string;
  className?: string;
}) {
  const [items, setItems] = useState<Headline[] | null>(null);
  const [total, setTotal] = useState(0);

  useEffect(() => {
    let cancelled = false;
    void fetchHeadlines({ name, category, start, end, limit }).then((page) => {
      if (cancelled) return;
      setItems(page?.items ?? []);
      setTotal(page?.total ?? 0);
    });
    return () => {
      cancelled = true;
    };
  }, [name, category, start, end, limit]);

  if (!items || items.length === 0) return null;

  return (
    <section className={cn("rounded-2xl border border-border bg-card p-5 sm:p-6", className)}>
      <div className="mb-3 flex items-start justify-between gap-3">
        <div className="min-w-0">
          <h2 className="text-lg font-bold text-foreground">{heading}</h2>
          <p className="mt-0.5 text-xs text-muted-foreground">
            {description ?? "레슬링 매체 RSS 헤드라인 · 제목은 기계 번역, 누르면 원문"}
          </p>
        </div>
        {moreHref && total > items.length && (
          <Link href={moreHref} className="shrink-0 text-sm text-brand-link hover:underline">
            {total}건 모두 보기 →
          </Link>
        )}
      </div>
      <ul className="divide-y divide-border">
        {items.map((headline) => (
          <li key={headline.url} className="py-2.5">
            <HeadlineItem headline={headline} />
          </li>
        ))}
      </ul>
    </section>
  );
}
