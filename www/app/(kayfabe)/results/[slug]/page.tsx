import Link from "next/link";
import { notFound } from "next/navigation";
import { PageHeader } from "@/components/page-header";
import { RelatedHeadlines } from "@/components/news/related-headlines";
import { PleResultsBoard } from "@/components/results/ple-results-board";
import { EventWikiIntro } from "@/components/results/event-wiki-intro";
import { PhotoCredits } from "@/components/wrestler-photo";
import { PleLogoPlate } from "@/components/wwe-logos";
import { photosForSide } from "@/lib/wrestler-photos";
import { getPleMatches } from "@/lib/wwe-ple-matches";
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
  // 승자만 사진이 서지만 누가 이길지 미리 모르므로 출전자 전원을 적는다 — 출처 줄은 넘쳐도 된다.
  const credited = [
    ...new Map(
      getPleMatches(ple.slug)
        .flatMap((m) => (m.format === "multi" ? m.competitors : [m.left, m.right]))
        .flatMap((c) => photosForSide(c.name))
        .map((item) => [item.name, item] as const),
    ).values(),
  ];

  return (
    <main className="mx-auto w-full max-w-6xl min-w-0 px-4 py-8 text-foreground sm:py-10">
      <div className="min-w-0">
        <nav className="flex flex-wrap items-center justify-between gap-3 text-sm">
          <Link
            href="/results"
            className="text-muted-foreground transition-colors hover:text-foreground"
          >
            ← 결과 목록
          </Link>
          <div className="flex gap-4">
            {prev && (
              <Link
                href={`/results/${prev.slug}`}
                className="text-muted-foreground transition-colors hover:text-foreground"
              >
                ← {prev.label}
              </Link>
            )}
            {next && (
              <Link
                href={`/results/${next.slug}`}
                className="text-muted-foreground transition-colors hover:text-foreground"
              >
                {next.label} →
              </Link>
            )}
          </div>
        </nav>

        <div className="mt-4 mb-8 flex flex-col-reverse gap-5 sm:flex-row sm:items-end sm:justify-between">
          <PageHeader
            title={ple.label}
            description={`${formatPleMonth(ple.month)} PLE 결과`}
            className="min-w-0"
          />
          <PleLogoPlate
            slug={ple.slug}
            className="self-start px-5 py-4 sm:self-auto"
            imgClassName="h-14 sm:h-20"
          />
        </div>

        <EventWikiIntro slug={ple.slug} className="mb-10" />

        <div className="grid grid-cols-1 gap-12 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
          <div className="min-w-0">
            <PleResultsBoard slug={ple.slug as PleSlug} />
            <PhotoCredits items={credited} className="mt-6 leading-relaxed" />
          </div>

          {reportWindow && (
            <RelatedHeadlines
              className="min-w-0"
              heading="리포트 기사"
              description="대회 당일부터 나흘 사이에 나온 PLE 결과·리뷰 헤드라인 · 제목은 기계 번역, 누르면 원문"
              category="ple"
              start={reportWindow.start}
              end={reportWindow.end}
              limit={8}
            />
          )}
        </div>
      </div>
    </main>
  );
}
