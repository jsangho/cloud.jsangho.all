import { ExternalLink } from "lucide-react";
import type { Headline } from "@/lib/data-center-api";
import { cn } from "@/lib/utils";
import { HeadlineSummaryDialog } from "@/components/news/headline-summary-dialog";

const CATEGORY_LABEL: Record<string, string> = {
  weekly: "위클리 리포트",
  ple: "PLE 리포트",
  news: "뉴스",
};

export function shortSource(domain: string): string {
  return domain.replace(/^www\./, "");
}

export function headlineTime(iso: string, withTime = true): string {
  return new Date(iso).toLocaleString("ko-KR", {
    month: "numeric",
    day: "numeric",
    ...(withTime ? { hour: "2-digit", minute: "2-digit", hour12: false } : {}),
    timeZone: "Asia/Seoul",
  });
}

/**
 * 헤드라인 한 줄 — **한국어 제목이 먼저, 원문이 그 아래**.
 *
 * 번역은 기계 번역이라 원문을 늘 함께 둔다(사람·대회 이름은 영어 그대로 두게 시켰다).
 * 번역이 아직 없으면 원문 한 줄만. 누르면 매체 원문이 새 창으로 열린다 — 본문은
 * 우리가 갖고 있지 않다.
 */
export function HeadlineItem({
  headline,
  compact = false,
  className,
}: {
  headline: Headline;
  /** 카드 안처럼 좁은 자리 — 원문 줄과 분류 칩을 뺀다. */
  compact?: boolean;
  className?: string;
}) {
  const main = headline.titleKo || headline.title;
  const showOriginal = Boolean(headline.titleKo) && !compact;
  const category = headline.category ? CATEGORY_LABEL[headline.category] : null;
  // 결과·리뷰 기사만 요약한다 — 일반 뉴스는 제목이 곧 내용이다.
  const summarizable = !compact && (headline.category === "weekly" || headline.category === "ple");

  const link = (
    <a
      href={headline.url}
      target="_blank"
      rel="noopener noreferrer"
      title={headline.titleKo ? headline.title : undefined}
      className={cn("group block min-w-0", className)}
    >
      <span
        className={cn(
          "flex items-start gap-1.5 text-foreground group-hover:underline",
          compact
            ? "text-xs text-muted-foreground group-hover:text-foreground"
            : "text-sm font-medium",
        )}
      >
        {compact && <ExternalLink className="mt-0.5 size-3 shrink-0" aria-hidden />}
        <span className={cn("min-w-0", compact && "truncate")}>{main}</span>
      </span>
      {showOriginal && (
        <span className="mt-0.5 block truncate text-xs text-muted-foreground">
          {headline.title}
        </span>
      )}
      <span
        className={cn(
          "mt-1 flex flex-wrap items-center gap-x-2 gap-y-1 text-xs text-muted-foreground",
          compact && "mt-0 pl-[18px]",
        )}
      >
        {!compact && category && (
          <span className="rounded-md border border-border px-1.5 py-0.5">
            {category}
            {headline.show ? ` · ${headline.show}` : ""}
          </span>
        )}
        {/* 제목에 이름이 없는 기사 — 지나가는 언급일 수 있어 따로 밝힌다(가면 선수 기사 등). */}
        {headline.matchedIn === "body" && <span>본문에서 언급 ·</span>}
        <span className="tabular-nums">
          {shortSource(headline.source)} · {headlineTime(headline.publishedAt, !compact)}
        </span>
      </span>
    </a>
  );

  if (!summarizable) return link;
  // 링크 안에 버튼을 넣을 수 없다(대화형 요소 중첩) — 링크 곁에 따로 세운다.
  return (
    <div className="flex items-start gap-3">
      <div className="min-w-0 flex-1">{link}</div>
      <span className="shrink-0 pt-0.5">
        <HeadlineSummaryDialog headline={headline} />
      </span>
    </div>
  );
}
