import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";

import { CaseDemo } from "@/components/portfolio/case-demo";
import { Emphasis } from "@/components/portfolio/emphasis";
import { FlowDiagram, FlowLegend, flowAnchorId } from "@/components/portfolio/flow-diagram";
import { PhotoCarousel } from "@/components/portfolio/photo-carousel";
import { DISPLAY, SiteShell } from "@/components/portfolio/site-shell";
import { CASES, findCase } from "@/lib/portfolio-cases";

/**
 * 프로젝트 상세 — `jsangho.cloud/cases/<slug>`.
 *
 * 메인과 같은 틀(`SiteShell`)을 쓴다. 큰 제목, 구분선으로 나뉜 항목, 사진은
 * 옆으로 넘기는 캐러셀이다. 도면과 시연영상은 그 자리에 그대로 둔다.
 *
 * 서버 컴포넌트다. 적힌 값은 전부 측정해 고정한 사실이다.
 */

type Props = { params: Promise<{ slug: string }> };

export function generateStaticParams() {
  return CASES.map((item) => ({ slug: item.slug }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params;
  const study = findCase(slug);
  if (!study) return {};

  return {
    title: `${study.name} — ${study.tagline}`,
    /* `lede` 첫 단락에는 강조 표시(`**`)가 섞여 있다. 메타 설명은 평문이라야
       하므로 여기서 떼어 낸다 — 검색 결과에 별표가 그대로 나가는 것을 막는다. */
    description: study.lede[0]?.replaceAll("**", ""),
  };
}

export default async function CasePage({ params }: Props) {
  const { slug } = await params;
  const study = findCase(slug);
  if (!study) notFound();

  const photos = [{ src: study.image, alt: study.imageAlt }, ...(study.gallery ?? [])];

  return (
    <SiteShell>
      <section className="mx-auto w-full max-w-5xl px-5 pt-14 sm:px-8 sm:pt-24">
        <h1 className={`${DISPLAY} text-5xl text-foreground sm:text-7xl`}>{study.name}</h1>
        <p className="mt-6 max-w-2xl text-lg leading-relaxed text-muted-foreground">
          {study.tagline}
        </p>

        <dl className="mt-10 divide-y divide-border border-y border-border">
          <Row label="기간" value={study.period} />
          {study.role && (
            <Row label="규모" value={`${study.role.team} · 담당 ${study.role.mine}`} />
          )}
        </dl>
      </section>

      <section className="mx-auto w-full max-w-5xl px-5 pt-12 sm:px-8" aria-label="프로젝트 사진">
        <PhotoCarousel photos={photos} />
      </section>

      {study.demo && (
        <section className="mx-auto w-full max-w-5xl px-5 pt-12 sm:px-8" aria-label="시연영상">
          <CaseDemo demo={study.demo} name={study.name} />
        </section>
      )}

      <section className="mx-auto w-full max-w-5xl px-5 pt-12 sm:px-8" aria-label="링크">
        <ul className="divide-y divide-border border-y border-border">
          {study.links.map((link) => (
            <li key={link.href}>
              <a
                href={link.href}
                className="group grid grid-cols-1 gap-1 py-5 sm:grid-cols-12 sm:gap-6"
              >
                <span
                  className={`text-lg font-bold sm:col-span-5 ${
                    link.primary ? "text-brand-link" : "text-foreground"
                  } group-hover:underline underline-offset-4`}
                >
                  {link.label}
                </span>
                <span className="font-mono text-sm text-muted-foreground sm:col-span-4">
                  {link.href.replace(/^https?:\/\//, "").replace(/\/$/, "")}
                </span>
                {link.note && (
                  <span className="text-sm text-muted-foreground sm:col-span-3">{link.note}</span>
                )}
              </a>
            </li>
          ))}
        </ul>
      </section>

      <Block id="why" title="왜 만들었나">
        <div className="flex max-w-2xl flex-col gap-4 text-lg leading-relaxed text-[#3D4147]">
          {study.lede.map((paragraph) => (
            <p key={paragraph}>
              <Emphasis text={paragraph} />
            </p>
          ))}
        </div>
      </Block>

      {study.role && (
        <Block id="role" title="업무 분담">
          <p className="max-w-2xl text-sm text-muted-foreground">
            팀 작업이라 적어 둡니다. 아래 도면에서 제 몫이 아닌 칸은 「팀원 담당」으로 표시했습니다.
          </p>
          <dl className="mt-5 divide-y divide-border border-y border-border">
            {study.role.members.map((member) => (
              <Row key={member.name} label={member.name} value={member.part} />
            ))}
          </dl>
        </Block>
      )}

      <Block id="facts" title="실측">
        <p className="max-w-2xl text-sm text-muted-foreground">
          측정한 값만 적었습니다. 측정하지 않은 칸은 비워 둡니다.
        </p>
        <dl className="mt-6 grid grid-cols-2 gap-x-8 gap-y-8 sm:grid-cols-3">
          {study.facts.map((fact) => (
            <div key={fact.label} className="border-t border-border pt-4">
              <dt className="text-sm text-muted-foreground">{fact.label}</dt>
              <dd className={`${DISPLAY} mt-2 text-4xl tabular-nums text-foreground`}>
                {fact.value}
              </dd>
              {fact.note && (
                <p className="mt-2 text-xs leading-relaxed text-muted-foreground">{fact.note}</p>
              )}
            </div>
          ))}
        </dl>
      </Block>

      {study.contest && (
        <Block id="contest" title="출품">
          <dl className="divide-y divide-border border-y border-border">
            <Row label="대회" value={study.contest.name} />
            <Row label="주최" value={study.contest.host} />
            <Row label="일정" value={study.contest.schedule} />
            <Row label="결과" value={study.contest.result} note={study.contest.resultNote} />
          </dl>
        </Block>
      )}

      <Block id="flows" title="기술 흐름">
        <p className="max-w-2xl text-sm leading-relaxed text-muted-foreground">
          도면 {study.flows.length}장입니다. 칸은 번호 순서대로 읽습니다. 각 칸 머리의 글은 그
          단계로 들어오는 조건이고, 한 칸 안의 카드는 나란히 일어나는 일입니다. 붉은 줄이 붙은
          부분은 그 자리에서 빠져나가는 길 — 반려·보류·폴백입니다.
        </p>
        <ol className="mt-5 flex flex-wrap gap-2">
          {study.flows.map((flow) => (
            <li key={flow.no}>
              <a
                href={`#${flowAnchorId(flow.no)}`}
                className="inline-flex items-baseline gap-2 rounded-full border border-border px-3 py-1.5 text-sm text-foreground transition-colors hover:bg-card-2"
              >
                <span className="tabular-nums text-muted-foreground">도 {flow.no}</span>
                {flow.title}
              </a>
            </li>
          ))}
        </ol>
        <div className="mt-5">
          <FlowLegend />
        </div>
        <div className="mt-6 flex flex-col gap-6">
          {study.flows.map((flow) => (
            <FlowDiagram key={flow.no} flow={flow} />
          ))}
        </div>
      </Block>

      <Block id="decisions" title="정한 것과 거부한 것">
        <p className="max-w-2xl text-sm text-muted-foreground">
          만든 것보다 안 만든 것이 설계입니다. 왜 그렇게 정했는지를 함께 적었습니다.
        </p>
        <ul className="mt-5 divide-y divide-border border-y border-border">
          {study.decisions.map((decision) => (
            <li
              key={decision.title}
              className="grid grid-cols-1 gap-2 py-6 sm:grid-cols-12 sm:gap-6"
            >
              <h3 className="text-lg font-bold text-foreground sm:col-span-4">{decision.title}</h3>
              <p className="text-base leading-relaxed text-[#3D4147] sm:col-span-8">
                <Emphasis text={decision.body} />
              </p>
            </li>
          ))}
        </ul>
      </Block>

      <Block id="trouble" title="트러블슈팅">
        {study.troubleshooting.length === 0 ? (
          <p className="max-w-2xl text-base text-muted-foreground">아직 기록된 문제가 없습니다.</p>
        ) : (
          <>
            <p className="max-w-2xl text-sm text-muted-foreground">
              운영과 개발에서 실제로 부딪힌 문제입니다. 원인과 고친 방법을 함께 적었습니다.
            </p>
            <ul className="mt-5 divide-y divide-border border-y border-border">
              {study.troubleshooting.map((item) => (
                <li
                  key={item.title}
                  className="grid grid-cols-1 gap-2 py-6 sm:grid-cols-12 sm:gap-6"
                >
                  <div className="sm:col-span-4">
                    <h3 className="text-lg font-bold text-foreground">{item.title}</h3>
                    {item.date && (
                      <p className="mt-1 text-sm tabular-nums text-muted-foreground">{item.date}</p>
                    )}
                  </div>
                  <div className="flex flex-col gap-3 sm:col-span-8">
                    <p className="text-lg font-semibold leading-snug text-brand-link">
                      {item.headline}
                    </p>
                    <p className="text-base leading-relaxed text-[#3D4147]">
                      <Emphasis text={item.body} />
                    </p>
                  </div>
                </li>
              ))}
            </ul>
          </>
        )}
      </Block>

      <Block id="stack" title="이 프로젝트에서 쓴 것">
        <p className="max-w-2xl text-sm text-muted-foreground">
          실제로 돌아가는 것만 적었습니다. 각 기술이 어디에 쓰이는지는 위 도면이 말합니다.
        </p>
        <dl className="mt-5 divide-y divide-border border-y border-border">
          {study.stack.map(({ group, items }) => (
            <div key={group} className="grid grid-cols-1 gap-2 py-4 sm:grid-cols-12 sm:gap-6">
              <dt className="text-sm font-semibold text-foreground sm:col-span-3">{group}</dt>
              <dd className="flex flex-wrap gap-1.5 sm:col-span-9">
                {items.map((item) => (
                  <span
                    key={item}
                    className="rounded-md border border-border px-2 py-1 text-xs text-muted-foreground"
                  >
                    {item}
                  </span>
                ))}
              </dd>
            </div>
          ))}
        </dl>
      </Block>

      <Block id="limits" title="아직 못 한 것">
        {/* 이 자리를 비워 두면 위의 전부가 과장이 된다 — 못 한 것을 적지 않은 포트폴리오는 다 됐다고 말하는 것과 같다. */}
        <ul className="flex max-w-2xl flex-col gap-4 text-base leading-relaxed text-[#3D4147]">
          {study.limits.map((limit) => (
            <li key={limit} className="border-l-2 border-border pl-4">
              <Emphasis text={limit} />
            </li>
          ))}
        </ul>
      </Block>

      <OtherCases slug={study.slug} />
    </SiteShell>
  );
}

/** 한 줄짜리 항목. 왼쪽 이름, 오른쪽 값 — 메인의 정보 표와 같은 모양이다. */
function Row({ label, value, note }: { label: string; value: string; note?: string }) {
  return (
    <div className="grid grid-cols-1 gap-1 py-4 sm:grid-cols-12 sm:gap-6">
      <dt className="text-sm text-muted-foreground sm:col-span-3">{label}</dt>
      <dd className="text-base text-foreground sm:col-span-9">
        {value}
        {note && <span className="mt-0.5 block text-sm text-muted-foreground">{note}</span>}
      </dd>
    </div>
  );
}

/** 섹션 머리와 본문. 메인의 「정보」 블록과 같은 간격을 쓴다. */
function Block({ id, title, children }: { id: string; title: string; children: React.ReactNode }) {
  return (
    <section
      id={id}
      className="mx-auto w-full max-w-5xl px-5 pt-20 sm:px-8"
      aria-labelledby={`${id}-title`}
    >
      <h2 id={`${id}-title`} className={`${DISPLAY} text-2xl text-foreground`}>
        {title}
      </h2>
      <div className="mt-6">{children}</div>
    </section>
  );
}

function OtherCases({ slug }: { slug: string }) {
  const others = CASES.filter((item) => item.slug !== slug);
  if (others.length === 0) return null;

  return (
    <section className="mx-auto w-full max-w-5xl px-5 pt-20 sm:px-8" aria-labelledby="others">
      <h2 id="others" className={`${DISPLAY} text-2xl text-foreground`}>
        다른 프로젝트
      </h2>
      <ul className="mt-6 divide-y divide-border border-y border-border">
        {others.map((item) => (
          <li key={item.slug}>
            <Link
              href={`/cases/${item.slug}`}
              className="group grid grid-cols-1 gap-2 py-7 sm:grid-cols-12 sm:items-baseline sm:gap-6"
            >
              <span
                className={`${DISPLAY} text-3xl text-foreground transition-colors group-hover:text-brand-link sm:col-span-4 sm:text-4xl`}
              >
                {item.name}
              </span>
              <span className="text-base text-muted-foreground sm:col-span-8">{item.tagline}</span>
            </Link>
          </li>
        ))}
      </ul>
    </section>
  );
}
