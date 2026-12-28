import { SiteShell, DISPLAY } from "@/components/portfolio/site-shell";

/**
 * 직접 만들어 배포한 사이트 목록.
 *
 * 메인 화면과 같은 구조를 쓴다 — 큰 제목, 한 줄씩 구분선으로 나뉜 항목.
 * 프로젝트 설명은 「프로젝트」 페이지에 있고, 여기서는 **열어 볼 수 있는 주소**만
 * 모은다. 목업인 것은 목업이라고 적는다 — 열어 보고 나서 속았다고 느끼지 않게.
 */

type SiteItem = {
  name: string;
  href: string;
  summary: string;
  /** 상태 한 줄. 운영 중이면 「운영 중」, 아니면 무엇이 다른지를 적는다. */
  status: string;
  /** 같은 프로젝트의 추가 링크 */
  extra?: { href: string; label: string };
};

const SITES: SiteItem[] = [
  {
    name: "KAYFABE",
    href: "https://kayfabe.jsangho.cloud",
    summary: "프로레슬링 경기 예측 · 데이터 분석 플랫폼",
    status: "운영 중",
  },
  {
    name: "GAON",
    href: "https://gaonai.cloud",
    summary: "문화유산 관광 플랫폼 — 관광동선 지도",
    status: "운영 중",
    extra: { href: "https://gaonai.cloud/vr/jongmyo.html", label: "종묘 3D 공간" },
  },
  {
    name: "SUPER-SUB",
    href: "https://supersub.jsangho.cloud",
    summary: "생활체육 용병 스카우팅 플랫폼",
    status: "목업 데이터 데모 — 예산 문제로 실제 영상 분석은 돌리지 않습니다",
  },
  {
    name: "SUNIL",
    href: "https://sunil.jsangho.cloud",
    summary: "석재 시공 자재 도매업체 사이트 — 품목 검색과 상담 챗봇",
    status: "운영 중 · 임시 주소",
  },
];

const LINK = "text-brand-link underline-offset-4 hover:underline";

export default function SitesPage() {
  return (
    <SiteShell>
      <div className="mx-auto w-full max-w-5xl px-5 pt-14 pb-8 sm:px-8 sm:pt-24">
        <h1 className={`${DISPLAY} text-5xl text-foreground sm:text-7xl`}>사이트</h1>
        <p className="mt-6 max-w-2xl text-lg leading-relaxed text-muted-foreground">
          직접 만들어 배포한 사이트입니다. 프로젝트 설명은 프로젝트 페이지에 있습니다.
        </p>
      </div>

      <section className="mx-auto w-full max-w-5xl px-5 pb-24 sm:px-8" aria-label="배포한 사이트">
        <ul className="divide-y divide-border border-y border-border">
          {SITES.map((site) => (
            <li
              key={site.name}
              className="grid grid-cols-1 gap-2 py-7 sm:grid-cols-12 sm:items-baseline sm:gap-6"
            >
              <span className={`${DISPLAY} text-3xl text-foreground sm:col-span-4 sm:text-4xl`}>
                {site.name}
              </span>

              <div className="flex flex-col gap-2 sm:col-span-8">
                <p className="text-base text-muted-foreground">{site.summary}</p>
                <p className="text-sm text-muted-foreground">{site.status}</p>
                <div className="mt-1 flex flex-wrap gap-x-6 gap-y-2 text-sm">
                  <a href={site.href} className={LINK}>
                    사이트 열기
                  </a>
                  {site.extra && (
                    <a href={site.extra.href} className={LINK}>
                      {site.extra.label}
                    </a>
                  )}
                </div>
              </div>
            </li>
          ))}
        </ul>
      </section>
    </SiteShell>
  );
}
