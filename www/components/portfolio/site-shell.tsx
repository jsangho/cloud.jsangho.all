import Link from "next/link";
import type { ReactNode } from "react";
import { AskPortfolio } from "@/components/portfolio/ask-portfolio";

/**
 * 포트폴리오 공통 틀 — 머리글 내비게이션과 바닥글 연락처.
 *
 * 포트폴리오는 밝은 종이 한 장이다. 제품(KAYFABE)의 토큰을 그대로 쓰지 않고,
 * 이 틀의 래퍼에서만 색 변수를 덮어쓴다. 전역 토큰(`globals.css`)은 건드리지
 * 않으므로 제품 화면의 색은 그대로다.
 *
 * 밝은 고정이라 다크 토글은 두지 않는다. 방문자의 OS 설정에 따라 채용 담당자가
 * 보는 색이 바뀌지 않아야 한다.
 *
 * 공개하는 것은 이름과 연락처뿐이다. 생년월일·주소·휴대폰은 여기 두지 않고,
 * 이력서 PDF도 그 정보가 들어 있어서 공개 사이트에 올리지 않는다.
 */

export const GITHUB_URL = "https://github.com/jsangho";
export const EMAIL = "leicestercity12968@gmail.com";
export const EMAIL_ALT = "lcfc1516@naver.com";

/** 제목 글꼴. 굵은 고딕을 조여서 쓴다 — 세리프는 이 화면에서 얇아 보였다. */
export const DISPLAY = "font-extrabold tracking-[-0.025em]";

const NAV = [
  { href: "/", label: "소개" },
  { href: "/projects", label: "프로젝트" },
  { href: "/demos", label: "데모" },
  { href: "/skills", label: "기술" },
  { href: "/sites", label: "사이트" },
] as const;

/**
 * 포트폴리오 전용 색. 종이 하나, 잉크 하나, 링크용 남색 하나로 끝난다.
 *
 * 글자 대비(WCAG AA): 본문 잉크 #17191C ≈ 17:1, 보조 글자 #5C616A ≈ 6:1,
 * 링크 #2A4FBF ≈ 6.5:1 — 모두 종이 #F5F6F4 위에서 잰 값이다.
 */
export const PF_THEME = [
  "min-h-dvh bg-background text-foreground antialiased",
  "[--background:#F5F6F4] [--foreground:#17191C]",
  "[--card:#F5F6F4] [--surface-card-2:#EBEDEA]",
  "[--muted-foreground:#5C616A] [--border:#D3D7DB]",
  "[--brand-link:#2A4FBF] [--ring:#2A4FBF]",
  "[--primary:#17191C] [--primary-foreground:#F5F6F4] [--brand-hover:#2E333B]",
  "[--team-a:#2A4FBF] [--team-b:#0F766E]",
].join(" ");

export function SiteShell({ children }: { children: ReactNode }) {
  return (
    <div className={PF_THEME}>
      <header className="mx-auto flex w-full max-w-5xl flex-wrap items-center justify-between gap-x-6 gap-y-3 px-5 py-6 sm:px-8">
        <Link href="/" className={`${DISPLAY} text-xl text-foreground`}>
          정상호
        </Link>

        <nav aria-label="주요 메뉴" className="flex flex-wrap gap-x-6 gap-y-1 text-sm">
          {NAV.map((item) => (
            <Link
              key={item.href}
              href={item.href}
              className="text-muted-foreground transition-colors hover:text-foreground"
            >
              {item.label}
            </Link>
          ))}
        </nav>
      </header>

      <main>{children}</main>

      <footer id="site-footer" className="mt-24 bg-foreground text-background">
        <div className="mx-auto w-full max-w-5xl px-5 py-16 sm:px-8 sm:py-20">
          <p className={`${DISPLAY} text-4xl sm:text-6xl`}>함께 일해요.</p>
          <div className="mt-8 flex flex-wrap gap-x-8 gap-y-3 text-base">
            <a
              href={`mailto:${EMAIL}`}
              className="underline underline-offset-4 decoration-background/40 hover:decoration-background"
            >
              {EMAIL}
            </a>
            <a
              href={`mailto:${EMAIL_ALT}`}
              className="underline underline-offset-4 decoration-background/40 hover:decoration-background"
            >
              {EMAIL_ALT}
            </a>
            <a
              href={GITHUB_URL}
              className="underline underline-offset-4 decoration-background/40 hover:decoration-background"
            >
              github.com/jsangho
            </a>
          </div>
          <p className="mt-12 text-sm text-background/60">정상호 · 2026</p>
        </div>
      </footer>

      <AskPortfolio />
    </div>
  );
}

/** 하위 페이지 머리말. 큰 제목과 한 문장 설명. */
export function PageHeading({ title, lede }: { title: string; lede: string }) {
  return (
    <header className="mx-auto w-full max-w-5xl px-5 pt-16 pb-12 sm:px-8 sm:pt-24">
      <h1 className={`${DISPLAY} text-5xl text-foreground sm:text-7xl`}>{title}</h1>
      <p className="mt-6 max-w-2xl text-lg leading-relaxed text-muted-foreground">{lede}</p>
    </header>
  );
}
