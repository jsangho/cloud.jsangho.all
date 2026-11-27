import { SiteShell, PageHeading } from "@/components/portfolio/site-shell";
import { TechStack } from "@/components/portfolio/tech-stack";
import { STACK } from "@/lib/portfolio-stack";

export default function SkillsPage() {
  return (
    <SiteShell>
      <PageHeading
        title="기술"
        lede="아래 프로젝트에서 실제로 돌아가는 것만 적었습니다. 칩에 마우스를 올리면 어디에 쓰였는지 보입니다."
      />
      <section className="mx-auto w-full max-w-5xl px-5 pb-20 sm:px-8" aria-label="기술 목록">
        <TechStack groups={STACK} />
      </section>
    </SiteShell>
  );
}
