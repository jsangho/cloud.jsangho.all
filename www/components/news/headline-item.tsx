import { ExternalLink } from "lucide-react";
import type { Headline } from "@/lib/data-center-api";
import { cn } from "@/lib/utils";
import { HeadlineSummaryDialog } from "@/components/news/headline-summary-dialog";
import { WrestlerAvatar } from "@/components/wrestler-photo";
import { photosInText } from "@/lib/wrestler-photos";
import { logoInText } from "@/lib/wwe-assets";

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
/**
 * 기사 앞 그림 (2026-12-29 사용자 — 「뉴스에 사진이 앞에 보이면」).
 *
 * **매체의 기사 사진을 가져오지 않는다** — 남의 저작물이다. 대신 제목에 나온 선수의 사진
 * (이미 출처를 다는 자유 사진·wwe.com 프로필), 없으면 대회·브랜드 로고, 그것도 없으면
 * 매체 이름 판. 원문 제목(영어)에서 찾는다 — 번역 제목은 이름 표기가 흔들린다.
 */
function HeadlineThumb({ headline }: { headline: Headline }) {
  const faces = photosInText(headline.title, 2);
  const box = "size-16 shrink-0 sm:size-20";
  if (faces.length === 1) {
    return <WrestlerAvatar photo={faces[0]!.photo} className={cn(box, "rounded-lg")} />;
  }
  if (faces.length > 1) {
    return (
      <span className={cn(box, "grid grid-cols-2 overflow-hidden rounded-lg")}>
        {faces.map((face) => (
          <WrestlerAvatar
            key={face.name}
            photo={face.photo}
            className="h-full w-full rounded-none"
          />
        ))}
      </span>
    );
  }
  const logo = logoInText(headline.title);
  return (
    <span
      aria-hidden
      className={cn(box, "dark flex items-center justify-center rounded-lg bg-card p-2")}
    >
      {logo ? (
        // eslint-disable-next-line @next/next/no-img-element -- 정적 로고, images.unoptimized 설정
        <img src={logo} alt="" className="max-h-full w-auto max-w-full object-contain" />
      ) : (
        <span className="font-sport text-center text-xs leading-tight text-muted-foreground">
          {shortSource(headline.source).replace(/\.(com|net|org)$/, "")}
        </span>
      )}
    </span>
  );
}

export function HeadlineItem({
  headline,
  compact = false,
  thumbnail = false,
  className,
}: {
  headline: Headline;
  /** 카드 안처럼 좁은 자리 — 원문 줄과 분류 칩을 뺀다. */
  compact?: boolean;
  /** 앞에 사진·로고를 세운다(뉴스 목록). 사진 출처는 그 화면이 단다. */
  thumbnail?: boolean;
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
      className={cn("group flex min-w-0 items-start gap-4", className)}
    >
      {thumbnail && !compact && <HeadlineThumb headline={headline} />}
      <span className="block min-w-0 flex-1">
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
