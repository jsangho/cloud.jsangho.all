import { SiteShell, DISPLAY } from "@/components/portfolio/site-shell";

/**
 * 배운 기능으로 만든 데모 목록.
 *
 * 프로젝트(팀이나 개인으로 끝까지 만든 작품)와 다르다. 특정 기능을 익히려고
 * 임시로 만들었고, 실제 데이터 없이 더미로 돈다. 설명 형식은 프로젝트 카드와
 * 같게 맞춘다 — 무엇을 하는지, 무엇이 더미인지, 아직 없는 것이 무엇인지.
 *
 * 🔴 fde 에서 만든 사이트는 **사용자가 「프로젝트로 넣어 달라」고 하기 전까지**
 * 여기에 둔다. 프로젝트 목록에 옮기는 것은 사용자 결정이다.
 */

type DemoItem = {
  name: string;
  href: string;
  summary: string;
  status: string;
  /** 무엇을 하는지, 무엇이 더미인지, 무엇이 아직 없는지. 문단 단위. */
  body: readonly string[];
  /** 시연용 로그인 계정. 실제 운영 계정이 아니라 이 데모에만 쓰는 것이다. */
  accounts?: readonly { role: string; id: string; password: string }[];
};

const DEMOS: DemoItem[] = [
  {
    name: "DeskCue",
    href: "https://deskcue.jsangho.cloud",
    summary: "행사 제안서를 받아 조건이 맞는지 검사하는 데모",
    status: "운영 중 — 모든 데이터는 더미이며 실제 고객 데이터는 없습니다",
    body: [
      "행사 제안서를 채팅으로 넣으면 공연·체험·판매 중 어떤 유형인지 나누고, 인원·예산·장비·일정을 뽑아 냅니다. 뽑은 값을 더미 장소 목록, 장비 재고, 예약 장부와 맞춰 수용 인원 초과나 장비 부족, 날짜 충돌을 알려 줍니다.",
      "같은 장소와 날짜는 한 건만 확정되고, 장비는 날짜별 남은 수량이 모자라면 확정하지 않습니다. 확정하지 못한 이유는 목록에 그대로 남습니다.",
      "분류·추출·채점은 모델이 낸 값이라 사람의 검토를 거치지 않았습니다. 견적·계약서·청구서 초안과 대시보드는 아직 만들지 않았습니다.",
    ],
    accounts: [
      { role: "운영자", id: "demo-staff", password: "password" },
      { role: "손님", id: "demo-customer", password: "password" },
    ],
  },
];

const LINK = "text-brand-link underline-offset-4 hover:underline";

export default function DemosPage() {
  return (
    <SiteShell>
      <div className="mx-auto w-full max-w-5xl px-5 pt-14 pb-8 sm:px-8 sm:pt-24">
        <h1 className={`${DISPLAY} text-5xl text-foreground sm:text-7xl`}>데모</h1>
        <p className="mt-6 max-w-2xl text-lg leading-relaxed text-muted-foreground">
          기능을 익히려고 임시로 만든 것입니다. 실제 데이터 없이 더미로 돌아가며, 프로젝트만큼
          완성되어 있지 않습니다.
        </p>
      </div>

      <section className="mx-auto w-full max-w-5xl px-5 pb-24 sm:px-8" aria-label="데모 목록">
        <ul className="divide-y divide-border border-y border-border">
          {DEMOS.map((demo) => (
            <li
              key={demo.name}
              className="grid grid-cols-1 gap-2 py-7 sm:grid-cols-12 sm:items-baseline sm:gap-6"
            >
              <span className={`${DISPLAY} text-3xl text-foreground sm:col-span-4 sm:text-4xl`}>
                {demo.name}
              </span>

              <div className="flex flex-col gap-2 sm:col-span-8">
                <p className="text-base text-muted-foreground">{demo.summary}</p>
                <p className="text-sm text-muted-foreground">{demo.status}</p>
                {demo.body.map((paragraph) => (
                  <p key={paragraph} className="text-sm leading-relaxed text-muted-foreground">
                    {paragraph}
                  </p>
                ))}
                {demo.accounts && (
                  <div className="text-sm text-muted-foreground">
                    <p className="font-semibold text-foreground">시연용 계정</p>
                    <ul className="mt-1 flex flex-col gap-1">
                      {demo.accounts.map((account) => (
                        <li key={account.id}>
                          {account.role}: ID <code>{account.id}</code> / 비밀번호{" "}
                          <code>{account.password}</code>
                        </li>
                      ))}
                    </ul>
                    <p className="mt-1">이 계정은 데모 전용이며 더미 데이터만 다룹니다.</p>
                  </div>
                )}
                <div className="mt-1 flex flex-wrap gap-x-6 gap-y-2 text-sm">
                  <a href={demo.href} className={LINK}>
                    데모 열기
                  </a>
                </div>
              </div>
            </li>
          ))}
        </ul>
      </section>
    </SiteShell>
  );
}
