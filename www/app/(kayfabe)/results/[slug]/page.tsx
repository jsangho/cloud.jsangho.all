import Link from "next/link";
import { notFound } from "next/navigation";
import { RelatedHeadlines } from "@/components/news/related-headlines";
import { PleResultsBoard } from "@/components/results/ple-results-board";
import {
  formatPleMonth,
  getPleBySlug,
  getPleStartIso,
  WWE_PLE_LISTED,
  WWE_PLE_MONTHLY_ORDER,
} from "@/lib/wwe-ple";
import type { PleSlug } from "@/lib/wwe-ple";

/**
 * 리포트 기사를 찾을 창 — 대회 첫날부터 나흘 뒤까지(UTC 발행일). 결과 기사는 대회가 끝난
 * 밤부터 이틀 안에 몰리고, 두 밤짜리 대회도 이 안에 든다. 날짜 미정이면 찾지 않는다.
 */
function pleReportWindow(startIso: string | null): { start: string; end: string } | null {
  if (!startIso) return null;
  const end = new Date(`${startIso}T00:00:00Z`);
  end.setUTCDate(end.getUTCDate() + 4);
  return { start: startIso, end: end.toISOString().slice(0, 10) };
}

type Props = { params: Promise<{ slug: string }> };

export function generateStaticParams() {
  return WWE_PLE_MONTHLY_ORDER.map((e) => ({ slug: e.slug }));
}

export default async function ResultsEventPage({ params }: Props) {
  const { slug } = await params;
  const ple = getPleBySlug(slug);
  const reportWindow = ple ? pleReportWindow(getPleStartIso(ple)) : null;
  if (!ple) notFound();

  // 감춘 대회는 이전/다음에 끼지 않는다 (`ple-event-detail`과 같은 규약).
  const idx = WWE_PLE_LISTED.findIndex((e) => e.slug === slug);
  const prev = idx > 0 ? WWE_PLE_LISTED[idx - 1] : undefined;
  const next = idx >= 0 && idx < WWE_PLE_LISTED.length - 1 ? WWE_PLE_LISTED[idx + 1] : undefined;

  return (
    <main className="min-h-[calc(100dvh-5.5rem)] w-full min-w-0 bg-stone-50 dark:bg-stone-900 px-4 py-10 text-stone-900 dark:text-stone-100">
      <div className="mx-auto w-full max-w-3xl min-w-0">
        <nav className="mb-8 flex flex-wrap items-center justify-between gap-3 text-sm">
          <Link
            href="/results"
            className="text-stone-500 transition-colors hover:text-stone-800 dark:hover:text-stone-200"
          >
            ← 결과 목록
          </Link>
          <div className="flex gap-2">
            {prev && (
              <Link
                href={`/results/${prev.slug}`}
                className="rounded-lg border border-stone-300/60 dark:border-stone-700/60 px-3 py-1 text-stone-500 dark:text-stone-400 hover:border-stone-500 hover:text-stone-800 dark:hover:text-stone-200"
              >
                {formatPleMonth(prev.month)}
              </Link>
            )}
            {next && (
              <Link
                href={`/results/${next.slug}`}
                className="rounded-lg border border-stone-300/60 dark:border-stone-700/60 px-3 py-1 text-stone-500 dark:text-stone-400 hover:border-stone-500 hover:text-stone-800 dark:hover:text-stone-200"
              >
                {formatPleMonth(next.month)}
              </Link>
            )}
          </div>
        </nav>

        <header className="mb-8 rounded-2xl border border-stone-300/70 dark:border-stone-600/70 bg-stone-100/50 dark:bg-stone-800/50 p-6">
          <span className="text-sm font-medium text-stone-500">
            {formatPleMonth(ple.month)} PLE
          </span>
          <h1 className="mt-1 text-3xl font-bold tracking-tight text-stone-900 dark:text-stone-50">
            {ple.label}
          </h1>
          <p className="mt-2 text-sm text-muted-foreground">
            등록된 승자는 누구나 확인할 수 있습니다. 등록·수정은 관리자 인증 후에만 가능합니다.
          </p>
        </header>

        <PleResultsBoard slug={ple.slug as PleSlug} />

        {reportWindow && (
          <RelatedHeadlines
            className="mt-8"
            heading="리포트 기사"
            description="대회 당일부터 나흘 사이에 나온 PLE 결과·리뷰 헤드라인 · 제목은 기계 번역, 누르면 원문"
            category="ple"
            start={reportWindow.start}
            end={reportWindow.end}
            limit={8}
          />
        )}
      </div>
    </main>
  );
}
