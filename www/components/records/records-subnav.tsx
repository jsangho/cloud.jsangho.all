"use client";

import { PageTabs } from "@/components/page-header";

const TABS = [
  { href: "/records", label: "선수 기록" },
  { href: "/records/champions", label: "챔피언" },
  { href: "/records/belts", label: "벨트" },
] as const;

/** 기록 화면 탭 — 데이터 센터·AI 예측과 같은 밑줄 탭이다(2026-12-28 통일). */
const ACTIVE_HREF = {
  players: "/records",
  champions: "/records/champions",
  belts: "/records/belts",
} as const;

export function RecordsSubnav({ active }: { active: keyof typeof ACTIVE_HREF }) {
  const activeHref = ACTIVE_HREF[active];
  return (
    <PageTabs
      tabs={TABS}
      isActive={(href) => href === activeHref}
      label="기록 메뉴"
      className="mb-8"
    />
  );
}
