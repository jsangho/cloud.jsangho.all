"use client";

import { useEffect, useState } from "react";
import { fetchEventWiki, type EventWikiProfile } from "@/lib/data-center-api";

/**
 * 대회 소개 — 위키백과 대회 문서 첫머리의 한국어 요약 (2026-12-29).
 *
 * CC BY-SA 라 출처 문서와 라이선스를 함께 단다. 요약이 없으면(수집 전·문서 없음) 그리지
 * 않는다. 끝난 대회는 첫머리에 결과가 들어 있어 요약에도 나올 수 있다 — 결과 화면이라 둔다.
 */
export function EventWikiIntro({ slug, className }: { slug: string; className?: string }) {
  const [profile, setProfile] = useState<EventWikiProfile | null>(null);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      const result = await fetchEventWiki(slug);
      if (!cancelled) setProfile(result);
    })();
    return () => {
      cancelled = true;
    };
  }, [slug]);

  if (!profile?.summaryKo) return null;
  return (
    <section aria-label="대회 소개" className={className}>
      <div className="flex max-w-4xl flex-col gap-2 text-sm leading-relaxed text-foreground sm:text-base">
        {profile.summaryKo
          .split("\n")
          .map((line) => line.trim())
          .filter(Boolean)
          .map((line, index) => (
            <p key={index}>{line.replace(/^-\s*/, "")}</p>
          ))}
      </div>
      <p className="mt-2 text-xs text-muted-foreground">
        출처: 위키백과{" "}
        <a
          href={profile.url}
          target="_blank"
          rel="noreferrer"
          className="text-brand-link underline-offset-4 hover:underline"
        >
          {profile.title}
        </a>{" "}
        (
        <a
          href="https://creativecommons.org/licenses/by-sa/4.0/deed.ko"
          target="_blank"
          rel="noreferrer"
          className="underline-offset-4 hover:underline"
        >
          CC BY-SA 4.0
        </a>
        ) · 첫 문단을 AI 가 한국어로 요약했습니다
      </p>
    </section>
  );
}
