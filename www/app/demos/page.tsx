import Link from "next/link";
import { SiteShell, PageHeading } from "@/components/portfolio/site-shell";
import { ProjectBanner } from "@/components/portfolio/project-banner";
import { DEMOS, findDemo } from "@/lib/portfolio-demos";

/**
 * 데모 목록 — 프로젝트 목록과 같은 행 모양을 쓴다.
 * 프로젝트처럼 보이게 하되, 데모는 임시로 기능을 익히려고 만든 것이라는 점을 제목과 소개에서 밝힌다.
 * 설명 전문은 상세 페이지(`/demos/<slug>`)에 있다.
 */

export default function DemosPage() {
  return (
    <SiteShell>
      <PageHeading
        title="데모"
        lede="기능을 익히려고 임시로 만든 것입니다. 실제 데이터 없이 더미로 돌아가며, 프로젝트만큼 완성되어 있지 않습니다."
      />

      <section className="mx-auto w-full max-w-5xl px-5 pb-24 sm:px-8" aria-label="데모 목록">
        {DEMOS.map((demo) => (
          <ProjectBanner
            key={demo.slug}
            project={{
              name: demo.name,
              tagline: demo.tagline,
              description: demo.summary,
              href: `/demos/${demo.slug}`,
              image: demo.image,
              imageAlt: demo.imageAlt,
              facts: [`기간 ${demo.period}`, "더미 데이터", `시연 계정 ${demo.accounts.length}개`],
            }}
          >
            <DemoDetail slug={demo.slug} />
          </ProjectBanner>
        ))}
        <div className="border-t border-border" />
      </section>
    </SiteShell>
  );
}

function DemoDetail({ slug }: { slug: string }) {
  const demo = findDemo(slug);
  if (!demo) return null;

  return (
    <div className="mt-2 flex flex-wrap gap-x-6 gap-y-2 border-t border-border pt-5 text-sm">
      {demo.links.map((link) => (
        <a
          key={link.href}
          href={link.href}
          className="text-brand-link underline-offset-4 hover:underline"
        >
          {link.label}
        </a>
      ))}
      <Link
        href={`/demos/${slug}`}
        className="text-foreground underline underline-offset-4 decoration-border hover:decoration-foreground"
      >
        자세히 보기
      </Link>
    </div>
  );
}
