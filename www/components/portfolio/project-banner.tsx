import Image from "next/image";
import Link from "next/link";
import type { ReactNode } from "react";
import { DISPLAY } from "@/components/portfolio/site-shell";

export type PortfolioProject = {
  name: string;
  tagline: string;
  /**
   * 혼자 만든 게 아닐 때 **어디까지가 내 몫인지** 적는다.
   * 없으면 개인 작업으로 읽힌다 — 팀 프로젝트는 반드시 채운다.
   */
  role?: { team: string; mine: string };
  description: string;
  /**
   * 상세 페이지 경로(`/cases/<slug>`). 바깥 사이트가 아니다 — 실제 사이트 링크는
   * 상세 페이지 안에 있다.
   */
  href: string;
  /** 프로젝트 메인 화면 캡처. `public/projects/` 아래. */
  image: string;
  imageAlt: string;
  /** 한 줄짜리 사실들. **실측값만 적는다.** */
  facts: string[];
};

/**
 * 프로젝트 행 — 카드가 아니라 구분선으로 나뉜 한 줄짜리 항목이다.
 *
 * 카드 격자는 어느 포트폴리오에서나 똑같이 보인다. 행으로 두면 이름·설명·사실이
 * 세로로 정렬돼 읽는 순서가 생기고, 눈이 한 프로젝트씩 훑고 내려간다.
 * 행 전체가 링크이고, 호버에는 제목에만 밑줄이 간다.
 */
export function ProjectBanner({
  project,
  children,
}: {
  project: PortfolioProject;
  /** 행 아래에 붙는 세부 내용. 페이지마다 다른 것을 넣는다. */
  children?: ReactNode;
}) {
  return (
    <article className="group grid grid-cols-1 gap-6 border-t border-border py-10 md:grid-cols-12 md:gap-10">
      <Link
        href={project.href}
        className="relative block aspect-[16/10] w-full overflow-hidden rounded-2xl border border-border bg-card-2 md:col-span-6"
      >
        <Image
          src={project.image}
          alt={project.imageAlt}
          fill
          sizes="(max-width: 768px) 100vw, 50vw"
          className="object-cover object-top"
        />
      </Link>

      <div className="flex flex-col gap-4 md:col-span-6">
        <div>
          <h3 className={`${DISPLAY} text-3xl text-foreground`}>
            <Link
              href={project.href}
              className="underline-offset-8 decoration-transparent transition-colors group-hover:underline group-hover:decoration-foreground"
            >
              {project.name}
            </Link>
          </h3>
          <p className="mt-1 text-base text-foreground">{project.tagline}</p>
        </div>

        {project.role && (
          <p className="text-sm text-muted-foreground">
            {project.role.team} · 담당 <span className="text-foreground">{project.role.mine}</span>
          </p>
        )}

        <p className="text-base leading-relaxed text-[#3D4147]">{project.description}</p>

        <ul className="mt-1 flex flex-col gap-1 text-sm tabular-nums text-muted-foreground">
          {project.facts.map((fact) => (
            <li key={fact}>{fact}</li>
          ))}
        </ul>

        {children}
      </div>
    </article>
  );
}
