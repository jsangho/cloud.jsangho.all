import Link from "next/link";
import { SiteShell, PageHeading, DISPLAY } from "@/components/portfolio/site-shell";
import { ProjectBanner } from "@/components/portfolio/project-banner";
import { CASES, findCase } from "@/lib/portfolio-cases";
import { PROJECTS } from "@/lib/portfolio-projects";

/**
 * 프로젝트 목록 — 행마다 핵심 결정과 링크를 함께 보여 준다.
 * 설명 전문은 상세 페이지(`/cases/<slug>`)에 있다.
 * 출품 기록은 프로젝트 아래에 따로 모았다.
 */

const LINK = "text-brand-link underline-offset-4 hover:underline";

export default function ProjectsPage() {
  return (
    <SiteShell>
      <PageHeading
        title="프로젝트"
        lede="직접 만든 서비스 세 개입니다. 각 항목의 주요 결정과 사이트 링크를 함께 적었고, 전체 설명은 상세 페이지에 있습니다."
      />

      <section className="mx-auto w-full max-w-5xl px-5 pb-8 sm:px-8" aria-label="프로젝트 목록">
        {PROJECTS.map((project) => (
          <ProjectBanner key={project.name} project={project}>
            <ProjectDetail href={project.href} />
          </ProjectBanner>
        ))}
        <div className="border-t border-border" />
      </section>

      <Contests />
    </SiteShell>
  );
}

/**
 * 행 아래 세부 내용 — 사이트 링크와 상세 페이지 링크.
 * 값은 전부 `lib/portfolio-cases.ts` 에서 읽는다. 여기에 사실을 적지 않는다.
 */
function ProjectDetail({ href }: { href: string }) {
  const slug = href.replace("/cases/", "");
  const item = findCase(slug);
  if (!item) return null;

  return (
    <div className="mt-2 flex flex-col gap-5 border-t border-border pt-5">
      <div className="flex flex-wrap gap-x-6 gap-y-2 text-sm">
        {item.links.map((link) => (
          <a key={link.href} href={link.href} className={LINK}>
            {link.label}
          </a>
        ))}
        <Link
          href={href}
          className="text-foreground underline underline-offset-4 decoration-border hover:decoration-foreground"
        >
          자세히 보기
        </Link>
      </div>
    </div>
  );
}

/**
 * 출품 기록 — 해커톤·경진대회에 낸 것.
 *
 * **여기에 사실을 새로 적지 않는다.** 내용은 전부 `lib/portfolio-cases.ts` 의
 * `contest` 에서 읽어 온다. 프로젝트 페이지와 상세 페이지에 같은 사실을 두 벌로
 * 적으면 한쪽만 고치는 날이 오고, 그때 어느 쪽이 맞는지 알 수 없게 된다.
 *
 * 결과는 배지가 아니라 글자로 적는다. 출품은 성취가 아니라 한 줄의 사실이다.
 */
function Contests() {
  const entries = CASES.filter((item) => item.contest != null);
  if (entries.length === 0) return null;

  return (
    <section className="mx-auto w-full max-w-5xl px-5 pb-20 sm:px-8" aria-labelledby="contests">
      <h2 id="contests" className={`${DISPLAY} text-2xl text-foreground`}>
        출품
      </h2>
      <p className="mt-2 text-base text-muted-foreground">
        해커톤과 경진대회에 낸 기록입니다. 받지 않은 상은 적지 않습니다.
      </p>

      <ul className="mt-8 divide-y divide-border border-y border-border">
        {entries.map((item) => {
          // `filter` 는 타입을 좁혀 주지 않는다. 위에서 걸렀으므로 여기서는 있다.
          const contest = item.contest;
          if (!contest) return null;

          return (
            <li key={item.slug}>
              <Link
                href={`/cases/${item.slug}`}
                className="group grid grid-cols-1 gap-2 py-5 sm:grid-cols-12 sm:gap-6"
              >
                <span className={`${DISPLAY} text-lg text-foreground sm:col-span-3`}>
                  {item.name}
                </span>

                <span className="text-base sm:col-span-6">
                  <span className="block text-foreground underline-offset-4 decoration-transparent transition-colors group-hover:underline group-hover:decoration-foreground">
                    {contest.name}
                  </span>
                  <span className="mt-0.5 block text-sm text-muted-foreground">{contest.host}</span>
                  <span className="mt-0.5 block text-sm tabular-nums text-muted-foreground">
                    {contest.schedule}
                  </span>
                </span>

                <span className="text-sm text-foreground sm:col-span-3 sm:text-right">
                  {contest.result}
                </span>
              </Link>
            </li>
          );
        })}
      </ul>
    </section>
  );
}
