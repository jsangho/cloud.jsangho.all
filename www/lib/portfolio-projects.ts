import type { PortfolioProject } from "@/components/portfolio/project-banner";

export const PROJECTS: PortfolioProject[] = [
  {
    name: "KAYFABE",
    tagline: "프로레슬링 경기 예측 · 데이터 분석 플랫폼",
    description:
      "세 개의 AI 에이전트가 각본 · 배당 · 소식을 근거로 경기 결과를 예측하고, 그 예측이 무엇을 읽고 나온 것인지를 함께 남깁니다. 적중률을 자랑하는 대신 그 숫자를 성적에 세도 되는지를 시스템이 스스로 판정합니다.",
    href: "/cases/kayfabe",
    image: "/projects/kayfabe-title.png",
    imageAlt: "KAYFABE 제목 화면 — 프로레슬링 경기 결과를 예측하고, 그 예측을 검증하는 플랫폼",
    facts: ["API 핸들러 48개", "테스트 1,349건", "아키텍처 계약 4", "커밋 422"],
  },
  {
    name: "SUPER-SUB",
    tagline: "멀티모달 용병 스카우팅 · RAG 검증 플랫폼",
    role: { team: "팀 프로젝트 · 4명", mine: "AI 영상 분석 에이전트" },
    description:
      "생활체육 경기 영상을 분석해 선수의 실력을 재고, 그 근거로 팀이 빈 자리에 맞는 용병을 찾는 플랫폼입니다. 저는 영상에서 자세를 수치로 재고 등급을 매겨 근거 문장까지 만드는 분석 에이전트를 맡았습니다 — 등급은 코드가 수치 구간으로 정하고, 언어 모델은 이미 정해진 등급의 설명만 씁니다.",
    /* 🔴 **상세 페이지로 보낸다** (2026-10-06). 전에는 목업 데모로 곧장 나갔다.
       목업이라는 안내가 레이블에만 있어서 누르고 나서야 보이는 구조였고,
       무엇보다 이 프로젝트의 알맹이(측정과 판단의 분리 · 8GB 제약 · 측정 신뢰
       장치 넷)는 데모 화면에 안 나타난다 — 데모는 GPU도 에이전트도 없는 사본이다.
       데모 링크는 `/cases/supersub` 안에 「목업」이라고 적어 함께 둔다. */
    href: "/cases/supersub",
    image: "/projects/supersub-home.jpg",
    imageAlt: "SUPER-SUB 서비스 첫 화면 — 초록 배경 위의 SUPERSUB 워드마크",
    facts: ["담당 커밋 290", "테스트 575건", "2026.08.20 – 10.27"],
  },
  {
    name: "GAON",
    tagline: "문화유산 관광 플랫폼 — 관광동선 지도와 3D 복원 공간",
    role: { team: "팀 프로젝트 · 4명", mine: "관광동선 지도 · 문화재 3D" },
    description:
      "문화유산을 지도 위에서 고르고, 복원된 건물 안을 걸어 다니며 보는 관광 플랫폼입니다. 저는 지도 화면과 3D 공간을 맡았습니다 — 지도는 한반도 밖을 덮어 시선을 가두고, 433MB짜리 복원 모델은 저장소에 두지 않고 바깥 저장소에서 받아 옵니다.",
    href: "/cases/gaon",
    image: "/projects/gaon-hero.png",
    imageAlt: "GAON 메인 화면 — 대한민국 구석구석을 AI와 함께 탐험하세요",
    facts: ["담당 커밋 11", "지도 화면 568/770줄", "2026.06.22 – 06.26"],
  },
  {
    name: "SUNIL",
    tagline: "석재 시공 자재 도매업체 사이트 · 규칙 기반 상담 챗봇",
    description:
      "실제 석재 자재 도매업체의 사이트입니다. ERP 품목 엑셀에서 가격을 빼고 4,564건을 정제해 검색 화면을 만들고, 그 위에 상담 챗봇을 올렸습니다. 운영 답은 언어 모델이 아니라 규칙과 검색이 만들고, 가격·구조 안전 판단은 사람에게 넘깁니다.",
    href: "/cases/sunil",
    image: "/projects/sunil-home.jpg",
    imageAlt: "선일에스에이엔티 첫 화면 — 석재 현장에 필요한 앙카·부자재·공구, 가게 간판 사진",
    facts: ["공개 품목 4,564건", "테스트 559개", "커밋 223", "2026.12.06 – 진행 중"],
  },
];
