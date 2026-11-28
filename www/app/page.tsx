import { existsSync } from "node:fs";
import path from "node:path";
import Image from "next/image";
import Link from "next/link";
import {
  SiteShell,
  DISPLAY,
  EMAIL,
  EMAIL_ALT,
  GITHUB_URL,
} from "@/components/portfolio/site-shell";
import { PROJECTS } from "@/lib/portfolio-projects";
import { AskPortfolio } from "@/components/portfolio/ask-portfolio";

/**
 * 개인 포트폴리오 — `www.jsangho.cloud` 의 첫 화면.
 *
 * 채용 담당자가 30초 안에 확인하는 것: 누구인지, 무엇을 만들었는지, 어떻게
 * 연락하는지. 그래서 위에서 아래로 한 번에 읽히는 순서로 쌓는다.
 *
 *   1. 프로필 — 사진, 이름, 한 줄 소개, 연락처
 *   2. 핵심 기술 — 한 줄짜리 요약 (자세한 것은 기술 페이지)
 *   3. 대표 프로젝트 — 사진 카드 세 장 (전체는 프로젝트 페이지)
 *   4. 정보 — 경력·교육·학력
 *   (화면 오른쪽 아래의 「포트폴리오에게 묻기」 패널은 어느 순서에도 속하지 않는다)
 *
 * 프로필 사진은 `public/profile.png` 에 올리면 자동으로 나온다. 없으면 이름
 * 첫 글자를 둔 빈 칸이 대신 나온다.
 *
 * 페이지 자체는 서버 컴포넌트다. 질문 패널만 클라이언트 컴포넌트로 따로 둔다.
 */

/** 경력·교육·학력은 이력서 그대로 옮긴다. 생년월일·주소·휴대폰은 싣지 않는다. */
const PROFILE: { label: string; value: string; note?: string }[] = [
  { label: "지원 직무", value: "풀스택 · AI 에이전트 개발" },
  {
    label: "경력",
    value: "선일공구상사 · 판매 및 운송",
    note: "사원 · 2025.04 – 2026.01 (10개월)",
  },
  { label: "교육", value: "IBM x RedHat · AI Transformation AX Academy 7기", note: "2026" },
  {
    label: "수상",
    value: "AI Transformation AX Academy 7기 프로젝트 발표회 · 장려상",
    note: "2026.10",
  },
  { label: "학력", value: "대입 검정고시", note: "2022.06" },
];

/** 핵심 기술 한 줄. 전체 목록과 설명은 기술 페이지에 있다. */
const CORE_SKILLS = [
  "Python",
  "FastAPI",
  "TypeScript",
  "Next.js",
  "PostgreSQL",
  "Docker",
  "AWS",
  "RAG",
  "PyTorch",
] as const;

export default function PortfolioPage() {
  return (
    <SiteShell>
      {/* ── 1. 프로필 ─────────────────────────────────────────────────── */}
      <section className="mx-auto grid w-full max-w-5xl grid-cols-1 gap-10 px-5 pt-14 pb-20 sm:px-8 sm:pt-24 md:grid-cols-12 md:items-center md:gap-12">
        <div className="flex justify-center md:col-span-4">
          <div className="relative aspect-[413/531] w-full max-w-[11rem] overflow-hidden rounded-2xl border border-border bg-card-2">
            <ProfilePhoto />
          </div>
        </div>

        <div className="md:col-span-8">
          <p className="text-base font-semibold text-brand-link">풀스택 · AI 에이전트</p>
          <h1 className={`${DISPLAY} mt-4 text-5xl leading-[1.06] text-foreground sm:text-7xl`}>
            정상호
          </h1>
          <p className="mt-6 max-w-xl text-lg leading-relaxed text-muted-foreground">
            AI를 활용해 풀스택 서비스를 만들고, AI 에이전트를 설계합니다. 모델이 자신 있게 틀리는
            자리에는 출력을 업무에 넣어도 되는지 판정하는 구조를 둡니다.
          </p>

          <ul className="mt-8 flex flex-col gap-2 text-base">
            <li>
              <a
                href={`mailto:${EMAIL}`}
                className="text-brand-link underline-offset-4 hover:underline"
              >
                {EMAIL}
              </a>
            </li>
            <li>
              <a
                href={`mailto:${EMAIL_ALT}`}
                className="text-brand-link underline-offset-4 hover:underline"
              >
                {EMAIL_ALT}
              </a>
            </li>
            <li>
              <a href={GITHUB_URL} className="text-brand-link underline-offset-4 hover:underline">
                github.com/jsangho
              </a>
            </li>
          </ul>
        </div>
      </section>

      {/* ── 2. 핵심 기술 ─────────────────────────────────────────────── */}
      <section className="mx-auto w-full max-w-5xl px-5 sm:px-8" aria-labelledby="core">
        <div className="flex flex-col gap-4 border-t border-border pt-8 sm:flex-row sm:items-baseline sm:gap-10">
          <h2 id="core" className={`${DISPLAY} shrink-0 text-2xl text-foreground`}>
            핵심 기술
          </h2>
          <ul className="flex flex-wrap gap-2">
            {CORE_SKILLS.map((skill) => (
              <li
                key={skill}
                className="rounded-md border border-border px-2.5 py-1 text-sm text-foreground"
              >
                {skill}
              </li>
            ))}
          </ul>
        </div>
        <p className="mt-4 text-sm">
          <Link
            href="/skills"
            className="text-foreground underline underline-offset-4 decoration-border hover:decoration-foreground"
          >
            기술 전체 보기
          </Link>
        </p>
      </section>

      {/* ── 3. 대표 프로젝트 ─────────────────────────────────────────── */}
      <section className="mx-auto w-full max-w-5xl px-5 pt-20 sm:px-8" aria-labelledby="featured">
        <div className="flex items-baseline justify-between gap-4">
          <h2 id="featured" className={`${DISPLAY} text-2xl text-foreground`}>
            대표 프로젝트
          </h2>
          <Link
            href="/projects"
            className="text-sm text-foreground underline underline-offset-4 decoration-border hover:decoration-foreground"
          >
            전체 보기
          </Link>
        </div>

        <ul className="mt-6 grid grid-cols-1 gap-6 md:grid-cols-3">
          {PROJECTS.map((project) => (
            <li key={project.name}>
              <Link href={project.href} className="group flex flex-col gap-4">
                <span className="relative block aspect-[16/9] w-full overflow-hidden rounded-2xl border border-border bg-card-2">
                  <Image
                    src={project.image}
                    alt={project.imageAlt}
                    fill
                    sizes="(max-width: 768px) 100vw, 33vw"
                    className="object-cover object-top transition-transform duration-200 group-hover:scale-[1.02]"
                  />
                </span>
                <span>
                  <span
                    className={`${DISPLAY} block text-xl text-foreground group-hover:text-brand-link`}
                  >
                    {project.name}
                  </span>
                  <span className="mt-1 block text-sm leading-relaxed text-muted-foreground">
                    {project.tagline}
                  </span>
                </span>
              </Link>
            </li>
          ))}
        </ul>
      </section>

      {/* ── 4. 정보 ────────────────────────────────────────────────── */}
      <section className="mx-auto w-full max-w-5xl px-5 pt-20 sm:px-8" aria-labelledby="profile">
        <h2 id="profile" className={`${DISPLAY} text-2xl text-foreground`}>
          정보
        </h2>

        <dl className="mt-6 divide-y divide-border border-y border-border">
          {PROFILE.map((row) => (
            <div key={row.label} className="grid grid-cols-1 gap-1 py-5 sm:grid-cols-12 sm:gap-6">
              <dt className="text-sm font-semibold text-foreground sm:col-span-2">{row.label}</dt>
              <dd className="text-base sm:col-span-10">
                <span className="text-foreground">{row.value}</span>
                {row.note && (
                  <span className="mt-0.5 block text-sm tabular-nums text-muted-foreground sm:ml-3 sm:mt-0 sm:inline">
                    {row.note}
                  </span>
                )}
              </dd>
            </div>
          ))}
        </dl>
      </section>

      {/* 화면 오른쪽 아래에 떠 있는 질문 패널 — 자리를 차지하지 않는다 */}
      <AskPortfolio />
    </SiteShell>
  );
}

/**
 * 프로필 사진 칸. `public/profile.png` 가 있을 때만 사진을 그린다 — 없으면
 * 깨진 이미지 아이콘 대신 이름 첫 글자만 든 빈 칸이 나온다.
 */
function ProfilePhoto() {
  const hasPhoto = existsSync(path.join(process.cwd(), "public", "profile.png"));

  if (hasPhoto) {
    return (
      <Image
        src="/profile.png"
        alt="정상호 프로필 사진"
        fill
        sizes="256px"
        className="object-cover object-top"
      />
    );
  }

  return (
    <span
      aria-hidden
      className={`${DISPLAY} absolute inset-0 flex items-center justify-center text-6xl text-muted-foreground`}
    >
      정
    </span>
  );
}
