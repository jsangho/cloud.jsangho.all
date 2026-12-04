/**
 * 데모 상세 데이터 — `/demos/<slug>`.
 *
 * 프로젝트(`portfolio-cases.ts`)와 달리 데모는 **임시로 기능을 익히려고 만든 것**이다.
 * 그래서 설명은 세 가지만 답한다: 무엇을 하는지, 무엇이 더미인지, 아직 없는 것이 무엇인지.
 *
 * 🔴 **「구현됨」은 실제로 확인한 것만 적는다.** 명세에 체크 표시가 있는 항목과
 * 직접 호출해 본 흐름만 이 목록에 넣는다. 명세에만 있고 체크가 없는 것은 「아직 없는 것」에 둔다.
 */

export type DemoAccount = { role: string; id: string; password: string };

export type DemoStudy = {
  slug: string;
  name: string;
  tagline: string;
  period: string;
  /** 목록 한 줄. 상세 페이지 첫 문장과 같은 사실만 쓴다. */
  summary: string;
  /** 메인 화면 캡처. `public/demos/` 아래. */
  image: string;
  imageAlt: string;
  /** 왜 만들었나. 단락. */
  lede: readonly string[];
  /** 실제로 동작하는 것. */
  works: readonly string[];
  /** 더미로 돌아가는 것. */
  dummy: readonly string[];
  /** 명세에 있으나 아직 만들지 않은 것. 빼면 위 목록이 과장이 된다. */
  notYet: readonly string[];
  accounts: readonly DemoAccount[];
  links: readonly { href: string; label: string }[];
};

const DESKCUE: DemoStudy = {
  slug: "deskcue",
  name: "DeskCue",
  tagline: "행사 제안서를 받아 조건이 맞는지 검사하는 데모",
  period: "2026-11-27 ~ 진행 중",
  summary: "행사 제안서를 받아 조건이 맞는지 검사하는 데모",
  image: "/demos/deskcue-home.png",
  imageAlt: "DeskCue 첫 화면 — 손님 화면과 운영 화면으로 들어가는 두 갈래",
  lede: [
    "행사 제안은 인원·예산·장비·일정이 글 속에 섞여 있어서, 운영 조건(수용 인원, 장비 재고, 예약 일정)을 매번 손으로 맞춰야 합니다. 이 과정을 자동 검사로 바꿔 보려고 만든 데모입니다.",
    "기능을 익히는 것이 목적이라 실제 고객이나 실제 장소 데이터는 넣지 않았습니다. 화면과 흐름이 돌아가는지를 확인하는 데 쓰입니다.",
  ],
  works: [
    "제안서를 채팅으로 넣으면 공연·체험·판매 중 유형을 나누고, 인원·예산·장비·일정을 뽑습니다.",
    "뽑은 값을 장소 목록, 장비 재고, 예약 일정과 맞춰 수용 인원 초과, 장비 부족, 날짜 충돌을 알려 줍니다.",
    "장소와 날짜가 있으면 예약 조회를 항상 실행합니다.",
    "손님은 가입한 뒤 운영팀이 승인해야 제안을 낼 수 있습니다. 가입 응답도 승인 전에는 제안을 낼 수 없다고 안내합니다.",
    "분류·추출·채점 결과를 평가 엑셀로 내려받을 수 있습니다.",
  ],
  dummy: [
    "장소, 장비 재고, 예약 장부는 모두 더미 데이터입니다.",
    "고객 정보는 시연용 계정 두 개뿐이며 실제 고객 데이터가 없습니다.",
    "분류·추출·채점은 모델이 낸 값입니다. 사람의 검토를 거치지 않았고, 정답 기준도 사람이 확인한 것이 아닙니다.",
  ],
  notYet: [
    "같은 장소와 날짜는 한 건만 확정되는 규칙, 장비의 날짜별 남은 수량 확인",
    "견적, 계약서, 청구서 초안",
    "대시보드와 확인 필요 대기열",
    "고객 관리(주최사별 제안 묶기)와 현장 체크리스트",
  ],
  accounts: [
    { role: "운영자", id: "demo-staff", password: "password" },
    { role: "손님", id: "demo-customer", password: "password" },
  ],
  links: [{ href: "https://deskcue.jsangho.cloud", label: "데모 열기" }],
};

const CLAUSELY: DemoStudy = {
  slug: "clausely",
  name: "Clausely",
  tagline: "보험 약관에서 질문에 맞는 근거 조항을 찾아 보여 주는 데모",
  period: "2026-11-28 ~ 진행 중",
  summary: "보험 약관에서 질문에 맞는 근거 조항을 찾아 원문으로 보여 주는 데모",
  image: "/demos/clausely-home.png",
  imageAlt: "Clausely 첫 화면 — 고객 질문 입력창과 근거 원문이 나올 자리",
  lede: [
    "약관은 길고 조항끼리 참조가 많아서, 질문에 답할 때 어느 쪽 조항을 봐야 하는지 찾기 어렵습니다. 질문과 가장 가까운 조항을 찾아 원문과 쪽 번호를 함께 보여 주면 확인이 빨라지는지 보려고 만든 데모입니다.",
    "답변 문장은 만들지 않습니다. 모델이 쓴 설명이 약관과 어긋날 수 있어서, 화면은 근거 원문만 보여 주고 판단은 읽는 사람에게 맡깁니다.",
  ],
  works: [
    "질문을 넣으면 벡터 검색과 키워드 검색을 합친 뒤 리랭커로 다시 골라 상위 5개 근거를 보여 줍니다.",
    "각 근거에 쪽 번호, 조항, 특약 여부를 붙이고 1위 근거를 따로 강조합니다.",
    "약관 밖 질문은 점수가 낮은 근거를 걸러내 근거 없음으로 돌려줍니다.",
  ],
  dummy: [
    "검색 대상은 대회에 제공된 보험 약관 PDF 한 부입니다. 실제 고객 계약이나 개인 정보는 없습니다.",
    "API와 LLM을 호출하지 않습니다. 검색과 리랭킹은 모두 서버 안에서 돌아갑니다.",
  ],
  notYet: [
    "근거를 바탕으로 한 답변 문장 생성과 그 답변의 근거 검증",
    "약관 여러 부를 대상으로 한 검색 범위 선택",
    "질문별 정답 기준을 둔 채점 결과 공개",
  ],
  accounts: [],
  links: [{ href: "https://clausely.jsangho.cloud", label: "데모 열기" }],
};

export const DEMOS: readonly DemoStudy[] = [DESKCUE, CLAUSELY];

export function findDemo(slug: string): DemoStudy | undefined {
  return DEMOS.find((item) => item.slug === slug);
}
