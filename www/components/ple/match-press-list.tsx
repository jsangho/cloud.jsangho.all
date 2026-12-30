import type { PressArticle } from "@/lib/data-center-api";

/**
 * 경기 카드 아래 「대회 전 보도」 몇 줄 (2026-12-30).
 *
 * **AI가 이 기사를 근거로 썼다고 말하지 않는다.** 서버가 아는 것은 "대회 전에 예측 자료에
 * 들어 있었고 제목이 이 경기 참가자를 언급한다"까지다 — 문구도 거기서 멈춘다.
 */
export function MatchPressList({ articles }: { articles: PressArticle[] }) {
  if (articles.length === 0) return null;
  return (
    <details className="mt-2 rounded-lg border border-border bg-card px-3 py-2 text-sm">
      <summary className="cursor-pointer text-xs font-semibold text-data">
        대회 전 보도 {articles.length}건 · 예측 자료에 들어 있던 기사
      </summary>
      <ul className="mt-2 flex flex-col gap-1.5">
        {articles.map((a) => (
          <li key={a.url} className="flex items-baseline gap-2">
            <a
              href={a.url}
              target="_blank"
              rel="noopener noreferrer"
              className="min-w-0 flex-1 truncate text-foreground underline-offset-4 hover:underline"
            >
              {a.title}
            </a>
            <span className="shrink-0 text-xs text-muted-foreground">
              {a.source.replace(/^www\./, "")} · {a.collectedAt.slice(5, 10).replace("-", ".")} 수집
            </span>
          </li>
        ))}
      </ul>
    </details>
  );
}
