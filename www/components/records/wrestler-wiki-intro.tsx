"use client";

import { useEffect, useState } from "react";
import { SectionHeading } from "@/components/section-heading";
import { fetchWrestlerWiki, type WrestlerWikiProfile } from "@/lib/data-center-api";

/**
 * 선수 소개 — 위키백과 첫 문단의 한국어 요약 + 정보 상자 몇 칸 (2026-12-29 사용자 「위키피디아에서
 * 가져올 만한 정보」).
 *
 * 위키백과 글은 CC BY-SA 라 **출처 문서 링크와 라이선스를 반드시 함께 단다.** 요약은 AI 가
 * 만든 것이라 그렇다고 밝힌다. 프로필이 아직 없는 선수(수집 전·문서 없음)는 구역째 그리지
 * 않는다 — 빈 칸을 세우지 않는다.
 */
const MONTHS = [
  "january",
  "february",
  "march",
  "april",
  "may",
  "june",
  "july",
  "august",
  "september",
  "october",
  "november",
  "december",
];

/**
 * 위키 정보 상자 날짜 → 한국어. 서버는 `YYYY` · `Month YYYY` · `Month D, YYYY` ·
 * `D Month YYYY` 넷만 저장한다. 그 밖의 꼴은 원문 그대로 둔다.
 */
function koreanDate(text: string): string {
  const parts = text.replace(",", "").split(/\s+/);
  const month = (word: string) => MONTHS.indexOf(word.toLowerCase()) + 1;
  if (parts.length === 1 && /^\d{4}$/.test(parts[0]!)) return `${parts[0]}년`;
  if (parts.length === 2 && month(parts[0]!) > 0) return `${parts[1]}년 ${month(parts[0]!)}월`;
  if (parts.length === 3 && month(parts[0]!) > 0)
    return `${parts[2]}년 ${month(parts[0]!)}월 ${parts[1]}일`;
  if (parts.length === 3 && month(parts[1]!) > 0)
    return `${parts[2]}년 ${month(parts[1]!)}월 ${parts[0]}일`;
  return text;
}

export function WrestlerWikiIntro({ name }: { name: string }) {
  const [profile, setProfile] = useState<WrestlerWikiProfile | null>(null);

  useEffect(() => {
    let cancelled = false;
    void (async () => {
      const result = await fetchWrestlerWiki(name);
      if (!cancelled) setProfile(result);
    })();
    return () => {
      cancelled = true;
    };
  }, [name]);

  if (!profile) return null;
  const aliases = profile.ringNames.filter((ringName) => ringName !== name);
  const facts = [
    profile.debut && { label: "데뷔", value: koreanDate(profile.debut) },
    profile.retired && { label: "은퇴", value: koreanDate(profile.retired) },
    aliases.length > 0 && { label: "다른 링네임", value: aliases.join(" · ") },
  ].filter((fact): fact is { label: string; value: string } => Boolean(fact));
  if (!profile.summaryKo && facts.length === 0) return null;

  return (
    <section aria-labelledby="wiki-intro">
      <SectionHeading id="wiki-intro" title="소개" className="mb-4" />
      <div className="grid grid-cols-1 gap-8 md:grid-cols-[minmax(0,2fr)_minmax(0,1fr)]">
        {profile.summaryKo ? (
          <div className="flex flex-col gap-2 text-sm leading-relaxed sm:text-base text-foreground">
            {profile.summaryKo
              .split("\n")
              .map((line) => line.trim())
              .filter(Boolean)
              .map((line, index) => (
                <p key={index}>{line.replace(/^-\s*/, "")}</p>
              ))}
          </div>
        ) : (
          <div />
        )}
        {facts.length > 0 && (
          <dl className="divide-y divide-border border-y border-border">
            {facts.map((fact) => (
              <div key={fact.label} className="flex gap-4 py-2.5 text-sm">
                <dt className="w-24 shrink-0 text-muted-foreground">{fact.label}</dt>
                <dd className="min-w-0 text-foreground">{fact.value}</dd>
              </div>
            ))}
          </dl>
        )}
      </div>
      <p className="mt-3 text-xs text-muted-foreground">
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
        ){profile.summaryKo && " · 첫 문단을 AI 가 한국어로 요약했습니다"}
      </p>
    </section>
  );
}
