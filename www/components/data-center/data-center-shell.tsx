"use client";

import { usePathname } from "next/navigation";
import type { ReactNode } from "react";
import { PageHeader, PageTabs } from "@/components/page-header";
import { WweArenaShell } from "@/components/wwe-arena-shell";
import { cn } from "@/lib/utils";

/**
 * 데이터 센터 공통 껍데기 (Phase 2).
 *
 * 여섯 화면이 같은 머리와 같은 탭을 쓴다. **탭은 여기 한 곳에만 있다** — 화면마다
 * 적으면 하나를 더할 때 여섯 곳을 고쳐야 한다.
 *
 * WWE 다크는 그대로 두되(같은 `WweArenaShell`) 안쪽은 대시보드 쪽으로 조인다:
 * 카드 표면·경계선 토큰을 쓰고, 장식보다 숫자가 먼저 오게 배치한다.
 *
 * **라벨은 한글이다** (2026-09-29 사용자 — "너무 AI 느낌이 나고 일반 유저가 보기
 * 어렵다"). 영어 대문자 여섯 탭은 이 화면을 아는 사람만 읽을 수 있었다. 라우트는
 * 그대로다 — 북마크와 외부 링크를 깨뜨리지 않는다.
 */
export const DATA_CENTER_TABS = [
  { href: "/data-center/wrestlers", label: "선수" },
  { href: "/data-center/matches", label: "경기" },
  { href: "/data-center/ple", label: "대회" },
  { href: "/data-center/championships", label: "벨트" },
  { href: "/data-center/origins", label: "출신" },
  { href: "/data-center/trainers", label: "트레이너" },
  { href: "/data-center/staff", label: "관계자" },
  { href: "/data-center/analytics", label: "차트" },
] as const;

const ROOT_HREF = "/data-center";
const ROOT_LABEL = "데이터 센터";

function isActive(pathname: string, href: string): boolean {
  return pathname === href || pathname.startsWith(`${href}/`);
}

export function DataCenterShell({
  title,
  description,
  children,
}: {
  title: string;
  description?: string;
  children: ReactNode;
}) {
  const pathname = usePathname();
  const isRoot = pathname === ROOT_HREF;

  return (
    <WweArenaShell>
      <div className="mx-auto w-full max-w-6xl min-w-0 px-4 py-8 sm:py-10">
        <PageHeader
          title={title}
          description={description}
          back={isRoot ? undefined : { href: ROOT_HREF, label: ROOT_LABEL }}
          className="mb-4"
        />
        <PageTabs
          tabs={DATA_CENTER_TABS}
          isActive={(href) => isActive(pathname, href)}
          label="데이터 센터 메뉴"
          className="mb-8"
        />

        {children}
      </div>
    </WweArenaShell>
  );
}

/** 큰 숫자 한 칸. **값이 `null`이면 대시**를 세운다 — 0으로 채우지 않는다. */
export function StatTile({
  value,
  label,
  note,
  tone = "default",
}: {
  value: number | string | null;
  label: string;
  note?: string;
  tone?: "default" | "data" | "gold";
}) {
  return (
    // 상자 없이 위에 가는 선 하나 — 홈 KPI 점수판과 같은 문법이다(2026-12-28 통일).
    <div className="flex flex-col justify-start border-t border-border pt-3 pb-1">
      <p
        className={cn(
          "text-3xl font-bold tabular-nums sm:text-4xl",
          tone === "data" && "text-data",
          tone === "gold" && "text-brand-link",
          tone === "default" && "text-foreground",
        )}
      >
        {value === null ? "—" : value}
      </p>
      {/* 한글 라벨이라 `uppercase tracking-[0.14em]`을 뺐다 — 자간을 벌린 한글은
          읽는 속도를 떨어뜨리고, 대문자 변환은 한글에 아무 일도 하지 않으면서
          영어 라벨만 남았을 때의 기계적인 인상만 남긴다. */}
      <p className="mt-1 text-xs font-medium text-muted-foreground">{label}</p>
      {note && <p className="mt-0.5 text-xs text-muted-foreground">{note}</p>}
    </div>
  );
}

/** 데이터를 못 받았을 때. **비어 있음과 고장을 구분해서 적는다.** */
export function DataUnavailable({ what }: { what: string }) {
  return (
    <div className="rounded-xl border border-dashed border-border bg-card/50 px-4 py-8 text-center">
      <p className="text-sm text-muted-foreground">{what}을(를) 불러오지 못했습니다.</p>
      <p className="mt-1 text-xs text-muted-foreground">
        서버가 응답하면 이 자리에 실제 데이터가 섭니다 — 임시 숫자를 채우지 않습니다.
      </p>
    </div>
  );
}

export function LoadingBlock({ rows = 3 }: { rows?: number }) {
  return (
    <div className="flex flex-col gap-3" aria-hidden>
      {Array.from({ length: rows }, (_, i) => (
        <div key={i} className="h-16 animate-pulse rounded-lg bg-surface-2" />
      ))}
    </div>
  );
}
