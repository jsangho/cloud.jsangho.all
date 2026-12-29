import Link from "next/link";
import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

type PageHeaderProps = {
  title: ReactNode;
  /** 제목 아래 한 줄 — 이 화면이 무엇을 보여 주는지. */
  description?: ReactNode;
  /** 돌아갈 곳이 있는 화면에서만 — 상위 화면 링크. */
  back?: { href: string; label: string };
  /** 제목 줄 오른쪽 끝 — 버튼 하나 정도. */
  action?: ReactNode;
  className?: string;
};

/**
 * 모든 화면의 머리글 — **왼쪽 정렬 · 디스플레이(Anton) 제목 · 설명 한 줄** (2026-12-28 통일).
 *
 * 예전에는 화면마다 달랐다: 가운데 정렬(순위표·기록), 왼쪽 정렬(데이터 센터·뉴스),
 * 서체도 셋(`font-sport`·`font-kr-hero`·`font-kr-display`)이었다. 홈 하단을 「굵은 잉크
 * 선으로 구역을 여는」 지면 문법으로 바꾸면서 머리글도 한 벌로 맞췄다. 구역 제목은
 * `SectionHeading` 이 맡는다.
 */
export function PageHeader({ title, description, back, action, className }: PageHeaderProps) {
  return (
    <header className={cn("mb-6", className)}>
      {back && (
        <Link
          href={back.href}
          className="inline-flex items-center gap-1 text-sm text-muted-foreground transition-colors hover:text-foreground"
        >
          <span aria-hidden>←</span>
          {back.label}
        </Link>
      )}
      <div
        className={cn("flex flex-wrap items-end justify-between gap-x-6 gap-y-3", back && "mt-2")}
      >
        <h1 className="font-sport text-4xl leading-none text-foreground sm:text-5xl">{title}</h1>
        {action}
      </div>
      {description && (
        <p className="mt-3 max-w-2xl text-sm text-muted-foreground sm:text-base">{description}</p>
      )}
    </header>
  );
}

type PageTab = { href: string; label: string };

/**
 * 화면 안 탭 — **칩이 아니라 밑줄**이다. 머리글 아래 가는 선 하나 위에 탭이 서고,
 * 지금 화면만 잉크 밑줄이 굵어진다. 예전 칩 탭은 활성 상태가 블루였는데, 탭은
 * 데이터가 아니라 길이라 블루의 뜻(AI·데이터)과 맞지 않았다.
 *
 * 모바일에서는 가로로 스크롤한다(줄바꿈보다 자리를 덜 먹는다).
 */
export function PageTabs({
  tabs,
  isActive,
  label,
  className,
}: {
  tabs: readonly PageTab[];
  isActive: (href: string) => boolean;
  label: string;
  className?: string;
}) {
  return (
    <nav aria-label={label} className={cn("-mx-4 overflow-x-auto px-4", className)}>
      <ul className="flex min-w-max items-end gap-5 border-b border-border">
        {tabs.map((tab) => {
          const active = isActive(tab.href);
          return (
            <li key={tab.href}>
              <Link
                href={tab.href}
                aria-current={active ? "page" : undefined}
                className={cn(
                  "-mb-px inline-flex h-10 items-center border-b-2 text-sm transition-colors",
                  active
                    ? "border-foreground font-semibold text-foreground"
                    : "border-transparent text-muted-foreground hover:text-foreground",
                )}
              >
                {tab.label}
              </Link>
            </li>
          );
        })}
      </ul>
    </nav>
  );
}
