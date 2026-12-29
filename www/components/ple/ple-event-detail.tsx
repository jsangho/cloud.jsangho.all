import Link from "next/link";
import { SectionHeading } from "@/components/section-heading";
import type { PleEventDetail } from "@/lib/wwe-ple-detail";
import type { PleSlug } from "@/lib/wwe-ple";
import {
  formatPleMonth,
  formatPleSchedule,
  WWE_PLE_LISTED,
  WWE_PLE_MONTHLY_ORDER,
} from "@/lib/wwe-ple";
import { PleMatchBracket } from "@/components/ple/ple-match-bracket";
import { WweArenaShell } from "@/components/wwe-arena-shell";
import { PleLogoPlate } from "@/components/wwe-logos";
import { PhotoCredits } from "@/components/wrestler-photo";
import { photosForSide } from "@/lib/wrestler-photos";
import { getPleMatches } from "@/lib/wwe-ple-matches";

type PleBase = (typeof WWE_PLE_MONTHLY_ORDER)[number];

type PleEventDetailViewProps = {
  ple: PleBase;
  detail: PleEventDetail;
};

export function PleEventDetailView({ ple, detail }: PleEventDetailViewProps) {
  // 감춘 대회는 이전/다음에 끼지 않는다. 그 대회 자신의 페이지에서는 `idx`가 -1이라
  // 양쪽 모두 `undefined`가 되고, 링크 없이 본문만 뜬다 — 주소를 아는 사람은 계속
  // 볼 수 있다(사후 재현 예측이 이 대회를 가리킨다).
  const idx = WWE_PLE_LISTED.findIndex((e) => e.slug === ple.slug);
  const prev = idx > 0 ? WWE_PLE_LISTED[idx - 1] : undefined;
  const next = idx >= 0 && idx < WWE_PLE_LISTED.length - 1 ? WWE_PLE_LISTED[idx + 1] : undefined;
  const credited = uniqueByName(
    getPleMatches(ple.slug).flatMap((m) =>
      (m.format === "multi" ? m.competitors : [m.left, m.right]).flatMap((c) =>
        photosForSide(c.name),
      ),
    ),
  );

  return (
    <WweArenaShell>
      <div className="mx-auto w-full max-w-6xl min-w-0 px-4 py-8 sm:py-10">
        <nav className="flex flex-wrap items-center justify-between gap-3 text-sm">
          <Link
            href="/ple"
            className="text-muted-foreground transition-colors hover:text-foreground"
          >
            ← PLE 목록
          </Link>
          <div className="flex gap-4">
            {prev && (
              <Link
                href={`/ple/${prev.slug}`}
                className="text-muted-foreground transition-colors hover:text-foreground"
              >
                ← {prev.label}
              </Link>
            )}
            {next && (
              <Link
                href={`/ple/${next.slug}`}
                className="text-muted-foreground transition-colors hover:text-foreground"
              >
                {next.label} →
              </Link>
            )}
          </div>
        </nav>

        {/* 머리글 — 다른 화면의 `PageHeader` 와 같은 왼쪽 정렬 · Oswald 제목이다
            (2026-12-28 통일). 예전의 그라데이션 배너 상자는 뺐다. */}
        <header className="mt-4 mb-10 flex flex-col-reverse gap-5 sm:flex-row sm:items-end sm:justify-between">
          <div className="min-w-0">
            <p className="text-sm font-semibold text-muted-foreground">
              {formatPleMonth(ple.month)} · {detail.signatureLabel}
            </p>
            <h1 className="mt-2 font-sport text-5xl leading-none text-foreground sm:text-6xl">
              {ple.label}
            </h1>
            <p className="mt-3 text-lg text-foreground sm:text-xl">{detail.tagline}</p>
            <p className="mt-2 text-sm text-muted-foreground">
              {formatPleSchedule(ple)} · {ple.highlight}
            </p>
          </div>
          {/* 대회 로고 — 흰 글자라 어두운 판 위에 선다. 로고가 없는 대회는 자리째 없다. */}
          <PleLogoPlate
            slug={ple.slug}
            className="self-start px-5 py-4 sm:self-auto"
            imgClassName="h-14 sm:h-20"
          />
        </header>

        {/*
         * ── 정보 계층 (KAYFABE 2.0 §9) ────────────────────────────────────
         * 경기(그 안에 AI 예측 · 내 예측 · 결과)가 주인공이라 넓은 왼쪽에, 이벤트 정보는
         * 오른쪽 곁에 둔다. 좁은 화면에서는 정보 → 경기 순으로 쌓인다(예전 순서 그대로).
         * 예측·포인트 로직은 한 줄도 안 건드렸다: `PleMatchBracket`이 그대로 들고 있다.
         */}
        <div className="grid grid-cols-1 gap-12 lg:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
          <section aria-labelledby="ple-matches" className="order-2 min-w-0 lg:order-1">
            <SectionHeading
              id="ple-matches"
              title="경기"
              note={
                <>
                  이길 쪽을 고르면 <span className="text-data">AI 예측</span>과 나란히 놓입니다.
                  투표와 배당은 카드 안 「근거 더 보기」에 있습니다.
                </>
              }
              className="mb-4"
            />
            <PleMatchBracket slug={ple.slug as PleSlug} />
            <PhotoCredits items={credited} className="mt-6 leading-relaxed" />
          </section>

          <PleHighlightsSection detail={detail} />
        </div>
      </div>
    </WweArenaShell>
  );
}

function PleHighlightsSection({ detail }: { detail: PleEventDetail }) {
  return (
    <section aria-labelledby="ple-info" className="order-1 min-w-0 lg:order-2">
      <SectionHeading id="ple-info" title="이벤트 정보" className="mb-2" />
      <ul className="divide-y divide-border">
        {detail.highlights.map((h) => (
          <li key={h.title} className="py-3">
            <p className="text-sm font-semibold text-foreground">{h.title}</p>
            <p className="mt-0.5 text-sm text-muted-foreground">{h.detail}</p>
          </li>
        ))}
      </ul>
    </section>
  );
}

function uniqueByName<T extends { name: string }>(items: T[]): T[] {
  return [...new Map(items.map((item) => [item.name, item])).values()];
}
