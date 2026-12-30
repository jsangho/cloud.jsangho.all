"use client";

import Link from "next/link";
import { usePathname, useRouter } from "next/navigation";
import { useEffect, useState, type ReactNode } from "react";
import { Menu, X } from "lucide-react";
import { KayfabeLogo } from "@/components/kayfabe-logo";
import { MORE_GROUPS, MoreMenu, isMorePath } from "@/components/more-menu";
import { WeatherWidget } from "@/components/weather-widget";
import { ThemeToggle } from "@/components/theme-toggle";
import { UserNavBadge } from "@/components/user-nav-badge";
import { useAuth } from "@/context/auth-context";
import { cn } from "@/lib/utils";

/**
 * 내비 링크 — 상자 없는 글자 링크 (2026-12-30 사용자 「내비가 페이지와 너무 다르다」).
 *
 * 예전엔 칸마다 테두리·채움·아이콘이 달린 pill 이었고 「랭킹」만 골드 챔피언 버튼이었다.
 * 카드 면 위에 글자만 세우고, 활성 항목은
 * DESIGN §4 Navigation 대로 메탈릭 골드 글자 + 아래 2px 줄이다. `Button` 위에 얹혀도
 * (더보기 트리거·로그아웃) 테두리·채움을 지운다.
 */
function navLinkClass(active: boolean) {
  return cn(
    "relative inline-flex h-9 items-center gap-1 rounded-none border-0 bg-transparent px-2.5 text-sm font-medium shadow-none transition-colors dark:bg-transparent dark:hover:bg-transparent",
    "text-muted-foreground hover:bg-transparent hover:text-foreground focus-visible:ring-brand-link/40",
    active &&
      "font-semibold text-brand-link after:absolute after:inset-x-2.5 after:-bottom-px after:h-0.5 after:bg-brand-link hover:text-brand-link",
  );
}

function NavLink({
  href,
  active,
  children,
  fullWidth = false,
}: {
  href: string;
  active: boolean;
  children: ReactNode;
  fullWidth?: boolean;
}) {
  return (
    <Link
      href={href}
      className={cn(navLinkClass(active), fullWidth && "w-full justify-start")}
      {...(active ? { "aria-current": "page" as const } : {})}
    >
      {children}
    </Link>
  );
}

export function Navbar() {
  const router = useRouter();
  const { user, logout, isReady } = useAuth();
  const pathname = usePathname();
  const [mounted, setMounted] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  useEffect(() => {
    setMobileOpen(false);
  }, [pathname]);

  const isHome = mounted && pathname === "/";
  const isPle = mounted && (pathname === "/ple" || pathname.startsWith("/ple/"));
  const isDataCenter = mounted && pathname.startsWith("/data-center");
  const isAiLab = mounted && pathname.startsWith("/ai-lab");
  const isRankings = mounted && pathname === "/rankings";
  const isRecords = mounted && (pathname === "/records" || pathname.startsWith("/records/"));
  const isNews = mounted && pathname === "/news";
  const isMore = mounted && isMorePath(pathname);
  const isAdmin = mounted && pathname === "/admin";
  const isLogin = mounted && pathname === "/login";
  const isMyInfo = mounted && pathname === "/my-info";
  const showAuth = mounted && isReady;
  const isUserAdmin = mounted && isReady && user?.role === "admin";

  function handleLogout() {
    logout();
    router.push("/");
    setMobileOpen(false);
  }

  const authControls = !showAuth ? (
    <div className="h-8 w-[7.5rem] animate-pulse rounded-md bg-card-2" aria-hidden />
  ) : user ? (
    <>
      <NavLink href="/my-info" active={isMyInfo} fullWidth={mobileOpen}>
        내 정보
      </NavLink>
      <button
        type="button"
        className={cn(navLinkClass(false), mobileOpen && "w-full justify-start")}
        onClick={handleLogout}
      >
        로그아웃
      </button>
      <UserNavBadge user={user} />
    </>
  ) : (
    <NavLink href="/login" active={isLogin} fullWidth={mobileOpen}>
      로그인
    </NavLink>
  );

  /** 메인 일곱 자리 (KAYFABE 2.0 + 뉴스). 데스크톱·모바일이 같은 목록을 그린다. */
  const mainNav = (fullWidth: boolean) => (
    <>
      <NavLink href="/" active={isHome} fullWidth={fullWidth}>
        홈
      </NavLink>
      <NavLink href="/ple" active={isPle} fullWidth={fullWidth}>
        PLE 예측
      </NavLink>
      <NavLink href="/data-center" active={isDataCenter} fullWidth={fullWidth}>
        데이터 센터
      </NavLink>
      <NavLink href="/ai-lab" active={isAiLab} fullWidth={fullWidth}>
        AI 예측
      </NavLink>
      <NavLink href="/rankings" active={isRankings} fullWidth={fullWidth}>
        랭킹
      </NavLink>
      <NavLink href="/records" active={isRecords} fullWidth={fullWidth}>
        기록
      </NavLink>
      <NavLink href="/news" active={isNews} fullWidth={fullWidth}>
        뉴스
      </NavLink>
    </>
  );

  return (
    // 카드 면 한 장 — 캔버스보다 한 단 밝다. 다크 면으로 올렸다가 「라이트인데 너무
    // 어둡다」(2026-12-30 사용자)로 내렸다. 테마를 따라간다.
    <header className="sticky top-0 z-50 w-full min-w-0 border-b border-border bg-card text-foreground">
      <div className="mx-auto flex w-full max-w-6xl min-w-0 items-center justify-between gap-2 px-4 py-3">
        <div className="flex min-w-0 shrink-0 items-center gap-2">
          <KayfabeLogo />
        </div>

        <nav className="hidden items-center gap-0.5 self-stretch lg:flex" aria-label="주요 메뉴">
          {mainNav(false)}
        </nav>

        <div className="hidden shrink-0 items-center gap-1.5 lg:flex">
          <MoreMenu active={isMore} triggerClassName={navLinkClass(isMore)} />
          <WeatherWidget />
          {isUserAdmin && (
            <NavLink href="/admin" active={isAdmin}>
              관리자
            </NavLink>
          )}
          {authControls}
          <ThemeToggle />
        </div>

        <div className="flex shrink-0 items-center gap-1.5 lg:hidden">
          <ThemeToggle />
          <button
            type="button"
            onClick={() => setMobileOpen((v) => !v)}
            aria-expanded={mobileOpen}
            aria-label={mobileOpen ? "메뉴 닫기" : "메뉴 열기"}
            className="inline-flex h-9 w-9 shrink-0 items-center justify-center rounded-lg text-foreground hover:bg-card-2"
          >
            {mobileOpen ? (
              <X className="size-5" aria-hidden />
            ) : (
              <Menu className="size-5" aria-hidden />
            )}
          </button>
        </div>
      </div>

      {mobileOpen && (
        <div className="border-t border-border px-4 py-3 lg:hidden">
          <nav className="mx-auto flex w-full max-w-6xl flex-col gap-0.5" aria-label="모바일 메뉴">
            {mainNav(true)}

            {/* 더보기 — 데스크톱의 드롭다운과 같은 목록을 펼쳐 둔다. */}
            {MORE_GROUPS.map((group, index) => (
              <div key={group.title ?? `group-${index}`} className="flex flex-col gap-0.5">
                <p className="px-1 pt-1 text-xs text-muted-foreground">{group.title ?? "더보기"}</p>
                {group.items.map((item) => (
                  <NavLink
                    key={item.href}
                    href={item.href}
                    active={mounted && pathname.startsWith(item.href)}
                    fullWidth
                  >
                    {item.label}
                  </NavLink>
                ))}
              </div>
            ))}

            {isUserAdmin && (
              <NavLink href="/admin" active={isAdmin} fullWidth>
                관리자
              </NavLink>
            )}
            {authControls}
            <div className="pt-1">
              <WeatherWidget />
            </div>
          </nav>
        </div>
      )}
    </header>
  );
}
