import Link from "next/link";
import { PageHeader } from "@/components/page-header";
import { PleEventGrid } from "@/components/ple-event-grid";
import { SectionHeading } from "@/components/section-heading";
import { WWE_PLE_MAIN, WWE_PLE_NXT } from "@/lib/wwe-ple";

export default function ResultsPage() {
  return (
    <main className="mx-auto w-full max-w-6xl min-w-0 px-4 py-8 text-foreground sm:py-10">
      <PageHeader
        title="PLE 경기 결과"
        description="대회를 고르면 경기별 확정 결과를 볼 수 있습니다. 결과는 예측 채점과 순위에 반영됩니다."
        action={
          <Link
            href="/ple"
            className="text-sm font-semibold text-brand-link underline-offset-4 hover:underline"
          >
            예측 페이지로 →
          </Link>
        }
        className="mb-10"
      />
      <section aria-labelledby="results-main">
        <SectionHeading id="results-main" title="메인 로스터" className="mb-4" />
        <PleEventGrid variant="large" hrefPrefix="/results" events={WWE_PLE_MAIN} />
      </section>
      <section aria-labelledby="results-nxt" className="mt-12">
        <SectionHeading id="results-nxt" title="NXT" className="mb-4" />
        <PleEventGrid variant="large" hrefPrefix="/results" events={WWE_PLE_NXT} />
      </section>
    </main>
  );
}
