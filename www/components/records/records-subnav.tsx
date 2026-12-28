"use client";

import { PageTabs } from "@/components/page-header";

const TABS = [
  { href: "/records", label: "선수 기록" },
  { href: "/records/champions", label: "챔피언" },
] as const;

/** 기록 화면 탭 — 데이터 센터·AI 예측과 같은 밑줄 탭이다(2026-12-28 통일). */
export function RecordsSubnav({ active }: { active: "players" | "champions" }) {
  const activeHref = active === "players" ? "/records" : "/records/champions";
  return (
    <PageTabs
      tabs={TABS}
      isActive={(href) => href === activeHref}
      label="기록 메뉴"
      className="mb-8"
    />
  );
}
