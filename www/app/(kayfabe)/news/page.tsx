"use client";

import { useSearchParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { PageHeader } from "@/components/page-header";
import { HeadlineItem } from "@/components/news/headline-item";
import { PhotoCredits } from "@/components/wrestler-photo";
import { photosInText } from "@/lib/wrestler-photos";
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
    <main className="mx-auto w-full max-w-6xl px-4 py-8 sm:py-10">
      <PageHeader
        title="레슬링 뉴스"
        description="매체 여섯 곳의 최신 헤드라인. 제목은 기계 번역이고 원문을 함께 단다."
        className="mb-4"
      />
      {name && (
        <p className="-mt-1 mb-4 text-sm text-foreground">
          <span className="font-semibold">{name}</span> 관련 기사만 보는 중
        </p>
      )}

      {/* 밑줄 탭 — 다른 화면의 `PageTabs` 와 같은 모양이다. 여기는 주소가 아니라 상태를
          바꾸는 탭이라 링크 대신 버튼을 쓴다. */}
      <div
        className="-mx-4 mb-4 flex min-w-max items-end gap-5 overflow-x-auto border-b border-border px-4"
        role="tablist"
        aria-label="기사 종류"
      >
        {TABS.map((t) => (
          <button
            key={t.key}
            type="button"
            role="tab"
            aria-selected={tab === t.key}
            onClick={() => setTab(t.key)}
            className={cn(
              "-mb-px h-10 border-b-2 text-sm transition-colors",
              tab === t.key
                ? "border-foreground font-semibold text-foreground"
                : "border-transparent text-muted-foreground hover:text-foreground",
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

      <div className="max-w-4xl border-y border-border">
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
                <HeadlineItem headline={headline} thumbnail />
              </li>
            ))}
          </ul>
        )}
        {state.loading && state.items.length === 0 && (
          <p className="py-10 text-center text-sm text-muted-foreground">불러오는 중…</p>
        )}
      </div>

      {/* 앞 그림에 쓴 선수 사진의 출처(CC BY 조건). */}
      <PhotoCredits
        items={[
          ...new Map(
            state.items.flatMap((h) => photosInText(h.title, 2)).map((f) => [f.name, f]),
          ).values(),
        ]}
        className="mt-6 max-w-4xl leading-relaxed"
      />

      {state.items.length < state.total && (
        <div className="mt-4 max-w-4xl text-center">
          <button
            type="button"
            onClick={() => void loadMore()}
            disabled={state.loading}
            className="h-8 rounded-full border border-border px-4 text-sm text-foreground hover:bg-card disabled:opacity-50"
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
