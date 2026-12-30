"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { Loader2 } from "lucide-react";
import { CompetitorRecordView } from "@/components/records/competitor-record-view";
import { RelatedHeadlines } from "@/components/news/related-headlines";
import { WikiPageviewsChart } from "@/components/records/wiki-pageviews-chart";
import { WweArenaShell } from "@/components/wwe-arena-shell";
import { fetchCompetitorProfile, type CompetitorProfile } from "@/lib/records-api";
import { fetchCompetitorTitleHistory } from "@/lib/title-history-api";
import { fetchWrestlerPleRecord, type PleCareerRecord } from "@/lib/data-center-api";
import type { TitleAcquisition } from "@/lib/title-history-api";

type RecordDetailState = {
  loading: boolean;
  profile: CompetitorProfile | null;
  titleHistory: TitleAcquisition[];
  career: PleCareerRecord | null;
  missing: boolean;
};

const initialState: RecordDetailState = {
  loading: true,
  profile: null,
  titleHistory: [],
  career: null,
  missing: false,
};

export default function RecordDetailPage() {
  const params = useParams();
  const rawName = typeof params.name === "string" ? params.name : "";
  const name = decodeURIComponent(rawName);

  const [state, setState] = useState<RecordDetailState>(initialState);
  const patchState = (patch: Partial<RecordDetailState>) =>
    setState((prev) => ({ ...prev, ...patch }));

  useEffect(() => {
    if (!name) {
      patchState({ loading: false, missing: true });
      return;
    }

    let cancelled = false;
    patchState({
      loading: true,
      missing: false,
      profile: null,
      titleHistory: [],
      career: null,
    });

    void (async () => {
      const [profile, titleHistory, career] = await Promise.all([
        fetchCompetitorProfile(name),
        fetchCompetitorTitleHistory(name),
        fetchWrestlerPleRecord(name),
      ]);
      if (cancelled) return;
      if (!profile) {
        patchState({ loading: false, missing: true });
        return;
      }
      patchState({
        loading: false,
        profile,
        titleHistory: titleHistory?.acquisitions ?? [],
        career,
      });
    })();

    return () => {
      cancelled = true;
    };
  }, [name]);

  return (
    <WweArenaShell>
      <div className="mx-auto w-full max-w-6xl px-4 py-8 sm:py-10">
        <nav className="mb-4 flex items-center justify-between gap-4">
          <Link
            href="/data-center/wrestlers"
            className="text-sm text-muted-foreground transition-colors hover:text-foreground"
          >
            ← 선수 목록
          </Link>
          {name && (
            <Link
              href={`/records/compare?a=${encodeURIComponent(name)}`}
              className="text-sm font-semibold text-brand-link underline-offset-4 hover:underline"
            >
              다른 선수와 비교 →
            </Link>
          )}
        </nav>

        {state.loading ? (
          <div className="flex items-center justify-center gap-2 border-y border-border py-10 text-sm text-muted-foreground">
            <Loader2 className="h-4 w-4 animate-spin text-brand-400/80" />
            불러오는 중…
          </div>
        ) : state.missing || !state.profile ? (
          <div className="border-y border-border py-10 text-center text-sm text-muted-foreground">
            <p>선수 정보를 찾을 수 없습니다.</p>
            <Link
              href="/data-center/wrestlers"
              className="mt-4 inline-block text-sm font-semibold text-brand-link underline-offset-4 hover:underline"
            >
              선수 목록으로 돌아가기
            </Link>
          </div>
        ) : (
          <div className="flex flex-col gap-12">
            <CompetitorRecordView
              profile={state.profile}
              titleHistory={state.titleHistory}
              career={state.career}
            />
            <WikiPageviewsChart name={state.profile.name} />
            <RelatedHeadlines
              heading="최근 기사"
              name={state.profile.name}
              moreHref={`/news?name=${encodeURIComponent(state.profile.name)}`}
            />
          </div>
        )}
      </div>
    </WweArenaShell>
  );
}
