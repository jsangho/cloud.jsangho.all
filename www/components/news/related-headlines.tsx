"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { HeadlineItem } from "@/components/news/headline-item";
import { fetchHeadlines, type Headline, type HeadlineCategory } from "@/lib/data-center-api";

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
    <section className={className}>
      {/* 상자 없이 잉크 선으로 연다 — 모든 화면의 구역 문법이다(2026-12-28 통일). */}
      <div className="mb-2 flex items-end justify-between gap-3 border-t-2 border-foreground pt-3">
        <div className="min-w-0">
          <h2 className="font-sport text-2xl leading-none text-foreground sm:text-3xl">
            {heading}
          </h2>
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
