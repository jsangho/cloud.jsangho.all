"use client";

import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { HeadlineItem } from "@/components/news/headline-item";
import { fetchHeadlines, type Headline, type HeadlineCategory } from "@/lib/data-center-api";
import { cn } from "@/lib/utils";

const PAGE_SIZE = 30;

const TABS: { key: HeadlineCategory | "all"; label: string; hint: string }[] = [
  { key: "all", label: "전체", hint: "WWE 관련 헤드라인 전부" },
  { key: "weekly", label: "위클리 리포트", hint: "Raw · SmackDown · NXT · Evolve 결과·리뷰" },
  { key: "ple", label: "PLE 리포트", hint: "PLE 결과·리뷰" },
  { key: "news", label: "뉴스", hint: "그 밖의 소식" },
];

type NewsState = {
  items: Headline[];
  total: number;
  loading: boolean;
  failed: boolean;
};

const initialState: NewsState = { items: [], total: 0, loading: true, failed: false };

/**
 * 레슬링 뉴스 — 허용 매체 여섯 곳의 RSS 헤드라인을 최신순으로.
 *
 * **본문은 없다.** 제목·출처·시각만 보여 주고 누르면 매체 원문으로 간다(우리가 기사를
 * 옮겨 싣지 않는다). 제목은 기계 번역이고 원문을 아래에 함께 둔다. AEW·TNA 같은 다른
 * 단체 소식과 팟캐스트 광고는 서버가 이미 걸렀다. `?name=`이 있으면 그 이름이 제목에
 * 있는 기사만.
 */
function NewsView() {
  const params = useSearchParams();
  const name = params.get("name")?.trim() || undefined;
  const [tab, setTab] = useState<HeadlineCategory | "all">("all");
  const [state, setState] = useState<NewsState>(initialState);

  useEffect(() => {
    let cancelled = false;
    setState(initialState);
    void fetchHeadlines({
      category: tab === "all" ? undefined : tab,
      name,
      limit: PAGE_SIZE,
    }).then((page) => {
      if (cancelled) return;
      setState({
        items: page?.items ?? [],
        total: page?.total ?? 0,
        loading: false,
        failed: page === null,
      });
    });
    return () => {
      cancelled = true;
    };
  }, [tab, name]);

  const loadMore = async () => {
    setState((s) => ({ ...s, loading: true }));
    const page = await fetchHeadlines({
      category: tab === "all" ? undefined : tab,
      name,
      limit: PAGE_SIZE,
      offset: state.items.length,
    });
    setState((s) => ({
      ...s,
      items: [...s.items, ...(page?.items ?? [])],
      loading: false,
      failed: page === null,
    }));
  };

  const activeHint = TABS.find((t) => t.key === tab)?.hint;

  return (
    <main className="mx-auto w-full max-w-4xl px-4 py-10">
      <header className="mb-6">
        <h1 className="font-sport text-3xl text-foreground">레슬링 뉴스</h1>
        <p className="mt-2 text-sm text-muted-foreground">
          Fightful · POST Wrestling · PWTorch · Wrestling Inc · Wrestling Headlines · WrestleTalk의
          헤드라인입니다. 제목은 기계 번역이라 원문을 함께 적었고, 누르면 매체 원문이 열립니다.
        </p>
        {name && (
          <p className="mt-2 text-sm text-foreground">
            <span className="font-semibold">{name}</span> 관련 기사만 보는 중
          </p>
        )}
      </header>

      <div className="mb-4 flex flex-wrap gap-2" role="tablist" aria-label="기사 종류">
        {TABS.map((t) => (
          <button
            key={t.key}
            type="button"
            role="tab"
            aria-selected={tab === t.key}
            onClick={() => setTab(t.key)}
            className={cn(
              "h-8 rounded-full border px-3 text-sm transition-colors",
              tab === t.key
                ? "border-foreground bg-foreground text-background"
                : "border-border bg-card text-muted-foreground hover:text-foreground",
            )}
          >
            {t.label}
          </button>
        ))}
      </div>
      <p className="mb-3 text-xs text-muted-foreground">
        {activeHint}
        {!state.loading && ` · ${state.total}건`}
      </p>

      <div className="rounded-2xl border border-border bg-card px-5">
        {state.items.length === 0 && !state.loading ? (
          <p className="py-10 text-center text-sm text-muted-foreground">
            {state.failed
              ? "기사를 불러오지 못했습니다. 잠시 뒤 다시 열어 주세요."
              : "아직 모인 기사가 없습니다. 여섯 시간마다 새로 모읍니다."}
          </p>
        ) : (
          <ul className="divide-y divide-border">
            {state.items.map((headline) => (
              <li key={headline.url} className="py-3.5">
                <HeadlineItem headline={headline} />
              </li>
            ))}
          </ul>
        )}
        {state.loading && state.items.length === 0 && (
          <p className="py-10 text-center text-sm text-muted-foreground">불러오는 중…</p>
        )}
      </div>

      {state.items.length < state.total && (
        <div className="mt-4 text-center">
          <button
            type="button"
            onClick={() => void loadMore()}
            disabled={state.loading}
            className="h-8 rounded-full border border-border bg-card px-4 text-sm text-foreground hover:bg-card-2 disabled:opacity-50"
          >
            {state.loading ? "불러오는 중…" : `더 보기 (${state.items.length}/${state.total})`}
          </button>
        </div>
      )}
    </main>
  );
}

export default function NewsPage() {
  return (
    <Suspense>
      <NewsView />
    </Suspense>
  );
}
