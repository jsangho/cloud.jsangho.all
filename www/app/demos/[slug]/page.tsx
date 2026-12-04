import type { Metadata } from "next";
import Image from "next/image";
import { notFound } from "next/navigation";
import { SiteShell, DISPLAY } from "@/components/portfolio/site-shell";
import { DEMOS, findDemo } from "@/lib/portfolio-demos";

/**
 * 데모 상세 — 무엇을 하는지, 무엇이 더미인지, 아직 없는 것이 무엇인지.
 * 설명 전문은 `lib/portfolio-demos.ts` 에 있다. 여기에는 사실을 적지 않는다.
 */

type Props = { params: Promise<{ slug: string }> };

export function generateStaticParams() {
  return DEMOS.map((item) => ({ slug: item.slug }));
}

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { slug } = await params;
  const demo = findDemo(slug);
  if (!demo) return {};
  return { title: `${demo.name} — 데모`, description: demo.tagline };
}

export default async function DemoPage({ params }: Props) {
  const { slug } = await params;
  const demo = findDemo(slug);
  if (!demo) notFound();

  return (
    <SiteShell>
      <section className="mx-auto w-full max-w-5xl px-5 pt-14 sm:px-8 sm:pt-24">
        <p className="text-sm text-muted-foreground">데모</p>
        <h1 className={`${DISPLAY} mt-2 text-5xl text-foreground sm:text-7xl`}>{demo.name}</h1>
        <p className="mt-6 max-w-2xl text-lg leading-relaxed text-muted-foreground">
          {demo.tagline}
        </p>

        <dl className="mt-10 divide-y divide-border border-y border-border">
          <Row label="기간" value={demo.period} />
          <Row label="성격" value="기능을 익히려고 만든 데모 · 더미 데이터" />
        </dl>
      </section>

      <section className="mx-auto w-full max-w-5xl px-5 pt-12 sm:px-8" aria-label="데모 화면">
        <div className="relative aspect-[16/10] w-full overflow-hidden rounded-2xl border border-border bg-card-2">
          <Image
            src={demo.image}
            alt={demo.imageAlt}
            fill
            sizes="(min-width: 1024px) 896px, 100vw"
            className="object-cover object-top"
          />
        </div>
      </section>

      <Block id="why" title="왜 만들었나">
        {demo.lede.map((paragraph) => (
          <p key={paragraph} className="text-base leading-relaxed text-muted-foreground">
            {paragraph}
          </p>
        ))}
      </Block>

      <Block id="works" title="실제로 동작하는 것">
        <ul className="flex flex-col gap-3">
          {demo.works.map((item) => (
            <li key={item} className="text-base leading-relaxed text-muted-foreground">
              {item}
            </li>
          ))}
        </ul>
      </Block>

      <Block id="dummy" title="더미로 돌아가는 것">
        <ul className="flex flex-col gap-3">
          {demo.dummy.map((item) => (
            <li key={item} className="text-base leading-relaxed text-muted-foreground">
              {item}
            </li>
          ))}
        </ul>
      </Block>

      {demo.accounts.length > 0 && (
        <Block id="accounts" title="시연용 계정">
          <p className="text-base text-muted-foreground">
            데모 전용 계정입니다. 실제 운영 계정이 아니며 더미 데이터만 다룹니다.
          </p>
          <ul className="mt-2 divide-y divide-border border-y border-border">
            {demo.accounts.map((account) => (
              <li key={account.id} className="grid grid-cols-1 gap-1 py-4 sm:grid-cols-12 sm:gap-6">
                <span className="text-base text-foreground sm:col-span-3">{account.role}</span>
                <span className="font-mono text-sm text-foreground sm:col-span-4">
                  ID {account.id}
                </span>
                <span className="font-mono text-sm text-foreground sm:col-span-5">
                  비밀번호 {account.password}
                </span>
              </li>
            ))}
          </ul>
        </Block>
      )}

      <Block id="not-yet" title="아직 없는 것">
        <ul className="flex flex-col gap-3">
          {demo.notYet.map((item) => (
            <li key={item} className="text-base leading-relaxed text-muted-foreground">
              {item}
            </li>
          ))}
        </ul>
      </Block>

      <section className="mx-auto w-full max-w-5xl px-5 pt-12 pb-24 sm:px-8" aria-label="링크">
        <ul className="divide-y divide-border border-y border-border">
          {demo.links.map((link) => (
            <li key={link.href}>
              <a
                href={link.href}
                className="group grid grid-cols-1 gap-1 py-5 sm:grid-cols-12 sm:gap-6"
              >
                <span className="text-lg font-bold text-brand-link group-hover:underline underline-offset-4 sm:col-span-5">
                  {link.label}
                </span>
                <span className="font-mono text-sm text-muted-foreground sm:col-span-7">
                  {link.href.replace(/^https?:\/\//, "").replace(/\/$/, "")}
                </span>
              </a>
            </li>
          ))}
        </ul>
      </section>
    </SiteShell>
  );
}

function Row({ label, value }: { label: string; value: string }) {
  return (
    <div className="grid grid-cols-1 gap-1 py-4 sm:grid-cols-12 sm:gap-6">
      <dt className="text-sm text-muted-foreground sm:col-span-3">{label}</dt>
      <dd className="text-base text-foreground sm:col-span-9">{value}</dd>
    </div>
  );
}

function Block({ id, title, children }: { id: string; title: string; children: React.ReactNode }) {
  return (
    <section className="mx-auto w-full max-w-5xl px-5 pt-16 sm:px-8" aria-labelledby={id}>
      <h2 id={id} className={`${DISPLAY} text-2xl text-foreground`}>
        {title}
      </h2>
      <div className="mt-4 flex flex-col gap-4">{children}</div>
    </section>
  );
}
