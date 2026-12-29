"use client";

import { useState } from "react";
import { ExternalLink, Languages, Loader2 } from "lucide-react";
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
  DialogTrigger,
} from "@/components/ui/dialog";
import {
  fetchHeadlineSummary,
  type Headline,
  type HeadlineSummaryResult,
} from "@/lib/data-center-api";

/**
 * 리포트 기사의 한국어 요약 팝업 (2026-12-29 사용자 결정 — 전문 번역이 아니라 **요약**).
 *
 * 기사는 외부 매체의 저작물이라 본문을 옮기지 않는다. 처음 열 때 서버가 원문을 읽어 AI 로
 * 요약하고 저장해 두며, 다음부터는 저장본이 바로 온다. 아래에 늘 원문 링크를 둔다.
 */
export function HeadlineSummaryDialog({ headline }: { headline: Headline }) {
  const [result, setResult] = useState<HeadlineSummaryResult | null>(null);
  const [loading, setLoading] = useState(false);

  const load = async () => {
    if (loading || result?.status === "ok") return;
    setLoading(true);
    setResult(await fetchHeadlineSummary(headline.url));
    setLoading(false);
  };

  return (
    <Dialog onOpenChange={(open) => open && void load()}>
      <DialogTrigger asChild>
        <button
          type="button"
          className="inline-flex items-center gap-1 rounded-md border border-border px-1.5 py-0.5 text-xs font-medium text-foreground transition-colors hover:bg-surface-2"
        >
          <Languages className="size-3" aria-hidden />
          한국어 요약
        </button>
      </DialogTrigger>
      <DialogContent
        className="max-h-[min(85dvh,760px)] overflow-y-auto sm:max-w-xl"
        showCloseButton
      >
        <DialogHeader>
          <DialogTitle className="text-base leading-snug sm:text-lg">
            {headline.titleKo || headline.title}
          </DialogTitle>
          <DialogDescription className="text-xs">
            {headline.titleKo && <span className="block">{headline.title}</span>}
            {headline.source.replace(/^www\./, "")} · AI 가 원문을 읽고 한국어로 요약했습니다. 원문
            전체를 옮긴 번역이 아닙니다.
          </DialogDescription>
        </DialogHeader>

        {loading ? (
          <p className="flex items-center gap-2 py-6 text-sm text-muted-foreground" role="status">
            <Loader2 className="size-4 animate-spin" aria-hidden />
            원문을 읽고 요약하는 중… 처음 여는 기사는 십여 초 걸립니다.
          </p>
        ) : result?.status === "ok" ? (
          <div className="flex flex-col gap-1.5 text-sm leading-relaxed text-foreground">
            {result.summary.summaryKo
              .split("\n")
              .map((line) => line.trim())
              .filter(Boolean)
              .map((line, index) => (
                <p key={index}>{line}</p>
              ))}
          </div>
        ) : result?.status === "error" ? (
          <div className="py-4 text-sm text-muted-foreground">
            <p>{result.message}</p>
            <button
              type="button"
              onClick={() => {
                setResult(null);
                void (async () => {
                  setLoading(true);
                  setResult(await fetchHeadlineSummary(headline.url));
                  setLoading(false);
                })();
              }}
              className="mt-2 text-sm font-semibold text-brand-link underline-offset-4 hover:underline"
            >
              다시 시도
            </button>
          </div>
        ) : null}

        <a
          href={headline.url}
          target="_blank"
          rel="noopener noreferrer"
          className="inline-flex items-center gap-1 self-start text-sm font-semibold text-brand-link underline-offset-4 hover:underline"
        >
          원문 보기
          <ExternalLink className="size-3.5" aria-hidden />
        </a>
      </DialogContent>
    </Dialog>
  );
}
